import subprocess, os, ipaddress, argparse, re, time, sys, ctypes, psutil, shutil, string, math

version = "1.0.0.7" # Version of the script

script_name= "kniic"

os_name = os.name
kashword_printed_on_terminal = False
# Get the terminal size
terminal_size = shutil.get_terminal_size()
# Extract width and height
terminal_width = terminal_size.columns
terminal_height = terminal_size.lines

# Variables for storing input parameters
interface_ip = ""
subnet_mask = ""
gateway_ip = ""
dns_ip = ""
dns_ip2 = ""
interface = ""
added_ip_dict = {}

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

def mask_to_prefix(mask: str) -> int:
    # Split into octets
    octets = mask.split(".")
    # Convert each octet to binary and count '1's
    binary_str = "".join([bin(int(octet))[2:].zfill(8) for octet in octets])
    return binary_str.count("1")

# Argument parser setup for command-line inputs
parser = argparse.ArgumentParser(description="grandstream zero configuration auto provisioning server")
parser.add_argument("-v", action="store_true", help="Print version info")
parser.add_argument("-i", help="Interface IP Address")
parser.add_argument("-n", help="Subnet Mask")
parser.add_argument("-g", help="Gateway IP Address")
parser.add_argument("-d1", help="DNS First IP Address")
parser.add_argument("-d2", help="DNS Second IP Address")
parser.add_argument("-V", "--verbose", action="store_true", help="Enable verbose mode")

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

# Verbose flag
VERBOSE_MODE = args.verbose

def log_verbose(message):
    """Print verbose messages if verbose mode is enabled."""
    if VERBOSE_MODE:
        print(f"[VERBOSE] {message}")

def get_ip_addresses():
    interfaces = {}
    result = os.popen('ipconfig').read()
    # log_verbose("result: " + str(result))
    wifi_pattern = re.compile(r"^wifi(-\d+)?$")
    ethernet_pattern = re.compile(r"^ethernet(-?\d+)?$")
    current_interface = None

    log_verbose("Ethernet or Wi-Fi" + " | IP Address" + " | Interface" )
    for line in result.split('\n'):
        if "adapter" in line:
            current_interface = line.split("adapter")[1].strip(" :\r")
        elif "IPv4 Address" in line:
            if current_interface:
                ip = line.split(":")[1].strip()
                log_verbose(str(bool(ethernet_pattern.match(current_interface.lower()) or wifi_pattern.match(current_interface.lower()))) + "  |  " + str(ip) + "  |  " + str(current_interface) )
                if bool(ethernet_pattern.match(current_interface.lower()) or wifi_pattern.match(current_interface.lower())):
                    log_verbose("Ethernet or Wi-Fi Interface" + current_interface)
                    interfaces[current_interface] = ip

    return interfaces

def display_interfaces(interfaces):
    index = 1
    for interface, ip in interfaces.items():
        # Show only Wi-Fi-x or Ethernet-x interfaces
        if interface.lower().startswith("wifi") or interface.lower().startswith("ethernet"):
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

def get_parent_process_name():
    ppid = os.getppid()
    parent = psutil.Process(ppid)
    return parent.name()

parent_name = get_parent_process_name().lower()

def clear_line(line_number):
    if 'cmd' in parent_name or 'cmd.exe' in parent_name:
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    print(f"\033[{line_number};1H\033[K", end='')

def blank_new_lines():
    print("\n" * (terminal_height - 2))  # Prints blank lines to push the output out of view.

def main():
    global interface_ip, subnet_mask, gateway_ip, dns_ip, dns_ip2, interface  # Declare globals
    blank_new_lines()
    clear_line(1)
    log_verbose("interface_ip: " + str(interface_ip))
    interfaces = get_ip_addresses()
    log_verbose("interfaces: " + str(interfaces))
    interface, INTERFACE_IP = choose_interface(interfaces)
    log_verbose("interface: " + str(interface) + "INTERFACE_IP: " + str(INTERFACE_IP))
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

    prefixlength = mask_to_prefix(subnet_mask)
    
    # Set static IP
    if VERBOSE_MODE:
        subprocess.run(['powershell', '-Command', f'Set-NetIPInterface -InterfaceAlias "{interface}"  -Dhcp Disabled'])
        log_verbose(f'Set-NetIPInterface -InterfaceAlias "{interface}"  -Dhcp Disabled')
        # subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip} -PolicyStore ActiveStore'])
        # log_verbose(f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip} -PolicyStore ActiveStore')
        subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip}'])
        log_verbose(f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip}')
        # Set primary DNS
        log_verbose(f'Set-DnsClientServerAddress -InterfaceAlias "{interface}" -ServerAddresses {dns_ip},{dns_ip2}')
        subprocess.run(['powershell', '-Command', f'Set-DnsClientServerAddress -InterfaceAlias "{interface}" -ServerAddresses {dns_ip},{dns_ip2}'])
    else:
        subprocess.run(['powershell', '-Command', f'Set-NetIPInterface -InterfaceAlias "{interface}"  -Dhcp Disabled'])
        # subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip} -PolicyStore ActiveStore | Out-Null'], capture_output=True)
        subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress {interface_ip} -PrefixLength {prefixlength} -DefaultGateway {gateway_ip} | Out-Null'], capture_output=True)
        # Set primary DNS
        subprocess.run(['powershell', '-Command', f'Set-DnsClientServerAddress -InterfaceAlias "{interface}" -ServerAddresses {dns_ip},{dns_ip2}'])

    while True:
        blank_new_lines()
        clear_line(1)
        print(f"Interface: \033[94m{interface}\n\033[0m\033[92m{interface_ip}/{prefixlength}\033[0m Gateway {gateway_ip}")
        for ip, cidr in added_ip_dict.items():
            print(f"\033[92m{ip}/{cidr}\033[0m")

        UI = input("\nADD - To add another IP interface on same network interface. \nREMOVE - To remove any network IP interface from same network interface.\n\nQUIT - To revert back to DHCP mode and release static settings.\n\n: ")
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
                        print("Invalid Subnet Mask. Please enter a valid Subnet Mask.")
                        continue
                except:
                    if is_valid_subnet_mask(ADD_subnet_mask):
                        break
                    else:
                        print("Invalid Subnet Mask. Please enter a valid Subnet Mask.")
            ADD_prefixlength = mask_to_prefix(ADD_subnet_mask)
            if VERBOSE_MODE:
                print(f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{ADD_interface_ip}" -PrefixLength {ADD_prefixlength}')
                subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{ADD_interface_ip}" -PrefixLength {ADD_prefixlength}'])
            else:
                subprocess.run(['powershell', '-Command', f'New-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{ADD_interface_ip}" -PrefixLength {ADD_prefixlength} | Out-Null'], capture_output=True)
            print(f'{interface}: {ADD_interface_ip} {ADD_prefixlength} ADDED\n')
            added_ip_dict[ADD_interface_ip] = ADD_prefixlength
            continue
        if UI.upper() == "REMOVE":
            while True:
                REMOVE_interface_ip = input("Enter Interface IP address > ")
                if is_valid_ip(REMOVE_interface_ip):
                    if is_valid_subnet_mask(REMOVE_interface_ip):
                        print("Entered value is Subnet Mask not IP Addresss")
                        continue
                    else:
                        break
                else:
                    print("Invalid IP address. Please enter a valid IPv4 address.")
            if REMOVE_interface_ip in added_ip_dict:
                if VERBOSE_MODE:
                    print(f'Remove-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{REMOVE_interface_ip}" -Confirm:$false')
                    subprocess.run(['powershell', '-Command', f'Remove-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{REMOVE_interface_ip}" -Confirm:$false'])
                else:
                    subprocess.run(['powershell', '-Command', f'Remove-NetIPAddress -InterfaceAlias "{interface}" -IPAddress "{REMOVE_interface_ip}" -Confirm:$false | Out-Null'], capture_output=True)
                print(f'{interface}: {REMOVE_interface_ip} REMOVED\n')
                added_ip_dict.pop(REMOVE_interface_ip)
            continue
        else:
            continue

# if __name__ == "__main__":
    # main()
try:
    if __name__ == "__main__":
        main()
except:
   print(f"\n{script_name} Stop Running.")

finally:
    # Switch IP to DHCP
    if interface != "":
        if VERBOSE_MODE:
            log_verbose(f'Set-NetIPInterface -InterfaceAlias "{interface}" -Dhcp Enabled')
        subprocess.run(['powershell', '-Command', f'Set-NetIPInterface -InterfaceAlias "{interface}" -Dhcp Enabled'])
        # Switch DNS to DHCP
        log_verbose(f'Set-DnsClientServerAddress -InterfaceAlias "{interface}" -ResetServerAddresses')
        subprocess.run(['powershell', '-Command', f'Set-DnsClientServerAddress -InterfaceAlias "{interface}" -ResetServerAddresses'])
        log_verbose(f'Remove-NetRoute -InterfaceAlias "{interface}" -DestinationPrefix "0.0.0.0/0" -Confirm:$false')
        subprocess.run(['powershell', '-Command', f'Remove-NetRoute -InterfaceAlias "{interface}" -DestinationPrefix "0.0.0.0/0" -Confirm:$false'])
        try:
            subprocess.run( ["ipconfig", "/renew", interface], capture_output=True, text=True, timeout=5) # give DHCP a few seconds )
            print("Switched back to DHCP mode")
        except subprocess.TimeoutExpired:
            print(f"Timeout: DHCP renew on {interface} took too long")

        print(f"\n[{script_name}_v{version}]:")