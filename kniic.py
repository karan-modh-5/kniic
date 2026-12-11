import subprocess, os, ipaddress, argparse, re, time, sys

version = "1.0.0.2" # Version of the script

script_name= "kniic"

# Variables for storing input parameters
interface_ip = ""
subnet_mask = ""
gateway_ip = ""
dns_ip = ""
dns_ip2 = ""
interface = ""

# Function to check if input is numeric
def is_numeric(input_str):
    return re.match(r"^\d{2,}$", input_str) is not None

# Function to validate if the input is a valid IP address
def is_valid_ip(ip):
    ip_pattern = re.compile(r"^(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\."
                            r"(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\."
                            r"(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\."
                            r"(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$") # Regular expression for IPv4
    return bool(ip_pattern.match(ip))  # Return True if valid, False otherwise    

# Function to validate subnet mask input
def is_valid_subnet_mask(subnet_mask):
    try:
        subnet = ipaddress.IPv4Network(f"0.0.0.0/{subnet_mask}", strict=False)  # Parse subnet mask
        return not subnet.with_prefixlen.endswith('/0')  # Ensure the subnet is valid
    except ValueError:
        return False

# Argument parser setup for command-line inputs
parser = argparse.ArgumentParser(description="grandstream zero configuration auto provisioning server")
parser.add_argument("-v", action="store_true", help="Print version info")
parser.add_argument("-i", help="Interface IP Address")
parser.add_argument("-n", help="Subnet Mask")
parser.add_argument("-g", help="Gateway IP Address")
parser.add_argument("-d1", help="DNS First IP Address")
parser.add_argument("-d2", help="DNS Second IP Address")

# Parse the command-line arguments
args = parser.parse_args()

# Handle version argument
if args.v:
    print(f"\n{script_name} version: {version}")
    sys.exit(0)

if args.i:
    if is_valid_ip(args.i):
        interface_ip = args.i

if args.n:
    try:
        if int(args.n) <= 32:
            print("Invalid IP address. Please enter a valid Subnet Mask.")
    except:
        if is_valid_subnet_mask(args.n):
            subnet_mask = args.n

if args.g:
    if is_valid_ip(args.g):
        gateway_ip = args.g

if args.d1:
    if is_valid_ip(args.d1):
        dns_ip = args.d1

if args.d2:
    if is_valid_ip(args.d2):
        dns_ip2 = args.d2

def get_ip_addresses():
    interfaces = {}
    result = os.popen('ipconfig').read()
    
    current_interface = None
    for line in result.split('\n'):
        if "adapter" in line:
            current_interface = line.split("adapter")[1].strip(" :\r")
        elif "IPv4 Address" in line:
            if current_interface:
                ip = line.split(":")[1].strip()
                if "wi-fi" in current_interface.lower() or "ethernet" in current_interface.lower():
                    interfaces[current_interface] = ip

    return interfaces

def display_interfaces(interfaces):
    index = 1
    for interface, ip in interfaces.items():
        # Show only Wi-Fi-x or Ethernet-x interfaces
        if interface.lower().startswith("wi-fi") or interface.lower().startswith("ethernet"):
            print(f"{index}. Interface: {interface}, IP Address: {ip}")
            index += 1

def choose_interface(interfaces):
    while True:
        display_interfaces(interfaces)
        try:
            choice = int(input("Choose network interface by entering the corresponding number: "))
            if 1 <= choice <= len(interfaces):
                chosen_interface = list(interfaces.items())[choice - 1]
                return chosen_interface
            else:
                print("Invalid number. Please enter a number corresponding to the listed interfaces.")
        except ValueError:
            print("Invalid input. Please enter a number.")

def main():
    global interface_ip, subnet_mask, gateway_ip, dns_ip, dns_ip2, interface  # Declare globals
    # print(interface_ip)
    interfaces = get_ip_addresses()
    interface, INTERFACE_IP = choose_interface(interfaces)
    # print(interface, INTERFACE_IP)
    if interface_ip == "":
        while True:
            interface_ip = input("Enter Interface IP address > ")
            if is_valid_ip(interface_ip):
                if is_valid_subnet_mask(interface_ip):
                    print("Entered value is Subnet Mask not IP Addresss")
                    continue
                else:
                    break
            else:
                print("Invalid IP address. Please enter a valid IPv4 address.")
    if subnet_mask == "":
        while True:
            print("Enter Subnet Mask default (255.255.255.0) > ", end="")
            subnet_mask = input() or "255.255.255.0"
            try:
                if int(subnet_mask) <= 32:
                    print("Invalid IP address. Please enter a valid Subnet Mask.")
                    continue
            except:
                if is_valid_subnet_mask(subnet_mask):
                    break
                else:
                    print("Invalid IP address. Please enter a valid Subnet Mask.")
    default_gateway = interface_ip.rsplit(".", 1)[0] + ".1"
    if gateway_ip == "":
        while True:
            print(f"Enter Gateway IP address default ({default_gateway}) > ", end="")
            gateway_ip = input() or default_gateway
            if is_valid_ip(gateway_ip):
                if is_valid_subnet_mask(gateway_ip):
                    print("Entered value is Subnet Mask not IP Addresss")
                    continue
                else:
                    break
            else:
                print("Invalid IP address. Please enter a valid IPv4 address.")
    if dns_ip == "":
        while True:
            dns_ip = input("Enter the DNS IP address default (8.8.8.8) > ") or "8.8.8.8"
            if is_valid_ip(dns_ip):
                if is_valid_subnet_mask(dns_ip):
                    print("Entered value is Subnet Mask not IP Addresss")
                    continue
                else:
                    break
            else:
                print("Invalid IP address. Please enter a valid IPv4 address.")
    if dns_ip2 == "":
        while True:
            dns_ip2 = input("Enter the DNS IP address default (1.1.1.1) > ") or "1.1.1.1"
            if is_valid_ip(dns_ip2):
                if is_valid_subnet_mask(dns_ip2):
                    print("Entered value is Subnet Mask not IP Addresss")
                    continue
                else:
                    break
            else:
                print("Invalid IP address. Please enter a valid IPv4 address.")

    # Set static IP
    subprocess.run(f'netsh interface ip set address name="{interface}" static {interface_ip} {subnet_mask} {gateway_ip}', shell=True)

    time.sleep(4)  # Wait before setting DNS

    # Set primary DNS
    subprocess.run(f'netsh interface ip set dns name="{interface}" static {dns_ip}', shell=True)

    # Add secondary DNS
    subprocess.run(f'netsh interface ip add dns name="{interface}" {dns_ip2} index=2', shell=True)

    while True:
        UI = input("ADD - To add another IP interface on same network interface. \nQUIT - To revert back to DHCP mode and release static settings.\n\n: ")
        if UI.upper() == "QUIT" or UI.upper() == "EXIT":
            break
        if UI.upper() == "ADD":
            while True:
                ADD_interface_ip = input("Enter Interface IP address > ")
                if is_valid_ip(ADD_interface_ip):
                    if is_valid_subnet_mask(ADD_interface_ip):
                        print("Entered value is Subnet Mask not IP Addresss")
                        continue
                    else:
                        break
                else:
                    print("Invalid IP address. Please enter a valid IPv4 address.")
            while True:
                print("Enter Subnet Mask default (255.255.255.0) > ", end="")
                ADD_subnet_mask = input() or "255.255.255.0"
                try:
                    if int(ADD_subnet_mask) <= 32:
                        print("Invalid IP address. Please enter a valid Subnet Mask.")
                        continue
                except:
                    if is_valid_subnet_mask(ADD_subnet_mask):
                        break
                    else:
                        print("Invalid IP address. Please enter a valid Subnet Mask.")
            # print(f'netsh interface ipv4 add address "{interface}" {ADD_interface_ip} {ADD_subnet_mask} SkipAsSource=True')
            subprocess.run(f'netsh interface ipv4 add address "{interface}" {ADD_interface_ip} {ADD_subnet_mask} SkipAsSource=True', shell=True)
            print(f'{interface}: {ADD_interface_ip} {ADD_subnet_mask} ADDED\n')

            continue

        else:
            continue

try:
    if __name__ == "__main__":
        main()
except:
   print(f"\n{script_name} Stop Running.")

finally:
    # Switch IP to DHCP
    if interface != "":
        subprocess.run(f'netsh interface ip set address name="{interface}" dhcp', shell=True)
        # Switch DNS to DHCP
        subprocess.run(f'netsh interface ip set dns name="{interface}" dhcp', shell=True)
        print("Switched back to DHCP mode")
        print(f"\n[{script_name}_v{version}]:")