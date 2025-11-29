import os
import getpass
import sys
import time # টাইম ডিলে ব্যবহারের জন্য

# Termux এর ডেটা ফাইল পাথ
DATA_DIR = '/data/data/com.termux/files/usr/share/'
LOCK_FILE = os.path.join(DATA_DIR, "usr_nd_pwd.txt")

# গ্লোবাল কনস্ট্যান্ট (রঙের কোড)
endc = '\033[0m'
red = '\033[31m'
green = '\033[32m'
yellow = '\033[33m'
blue = '\033[34m'
magneto = '\033[36m'

# --- ব্যানার ডিসপ্লে ফাংশন ---
def display_banner():
    os.system('clear')
    try:
        os.system('figlet -c -k -f slant Termux-Lock | lolcat')
        print(magneto + '\n\t\t[ ★ Termux - Lock ★ ]\n', endc)
    except:
         print("\n[ ★ Termux - Lock ★ ]")
         print("Please install figlet and lolcat for better experience.\n")

# --- মেনু ফাংশন ---
def main_menu():
    dash = '-'
    print(blue + '\n' + dash * 15 + 'Setup Menu' + dash * 15)
    print(yellow + '''
    1. Register (Set New Lock)
    2. Remove Lock
    3. Exit Setup\n''' + endc)
    print(blue + '\n' + dash * 13 + 'Select option' + dash * 13)

# --- রেজিস্ট্রেশন ফাংশন ---
def register():
    dash = '-'
    print(blue + '\n' + dash * 15 + 'Register' + dash * 15)
    
    usr = input(blue + '\nEnter username : ' + endc).strip()
    pw = getpass.getpass(prompt=green + '\nEnter password : ' + endc, stream=sys.stderr)
    rpw = getpass.getpass(prompt=green + '\nRetype password : ' + endc, stream=sys.stderr)

    if pw == rpw and usr:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            
        try:
            with open(LOCK_FILE, 'w') as usrpwd:
                usrpwd.write(usr + '\n')
                usrpwd.write(pw + '\n')
            print(magneto + '\nRegistered Successfully.')
            print(yellow + "Please restart Termux to activate the lock." + endc)
            time.sleep(2)
        except Exception as e:
            print(red + f"Error saving file: {e}")
            
    elif not usr:
         print(red + "Username cannot be empty.")
    else:
        print(red + "Password doesn't match")
        
    print(blue + '\n' + dash * 15 + 'Complete' + dash * 15)

# --- লগইন ফাংশন (লকিং মোড) ---
def lock_login():
    
    if not os.path.exists(LOCK_FILE):
        return True # লক ফাইল না থাকলে, টার্মিনাল চালু হতে দিন

    display_banner()
    authenticated = False
    attempts = 0
    max_attempts = 3

    while not authenticated and attempts < max_attempts:
        if attempts > 0:
            print(red + f"\n[!] Invalid credentials. {max_attempts - attempts} attempts remaining.")

        username = input(yellow + '\n\t[+] Username : ' + endc).strip()
        password = getpass.getpass(prompt=yellow + '\n\t[*] Password : ' + endc, stream=sys.stderr)

        attempts += 1
        
        try:
            with open(LOCK_FILE, 'r') as usrpwd:
                lines = usrpwd.readlines()
                
            if len(lines) >= 2:
                stored_usr = lines[0].strip()
                stored_pwd = lines[1].strip()
                
                if username == stored_usr and password == stored_pwd:
                    authenticated = True
                else:
                    authenticated = False
            else:
                print(red + '\n\tLock file corrupted. Running setup menu.')
                time.sleep(2)
                return True # যদি ফাইল করাপ্ট হয়, তাহলে টার্মিনাল চালু করে সেটআপ মেনু দেখান
                
        except Exception as e:
            print(red + f'\n\tAn error occurred: {e}' + endc)
            authenticated = False

    if authenticated:
        # সফল লগইন, টার্মিনাল পরিষ্কার করুন এবং Termux চালু করুন
        os.system('clear')
        print(green + '\n\t\t[★] Welcome to the Termux [★]\n' + endc)
        return True
    else:
        # ব্যর্থ লগইন, Termux বন্ধ করুন
        print(red + f"\n[!!!] Maximum attempts reached. Termux is closing... [!!!]" + endc)
        time.sleep(2)
        try:
            # Termux বন্ধ করার কমাণ্ড
            os.system('pkill -9 com.termux') 
        except:
            sys.exit() # pkill কাজ না করলে
        return False

# --- রিমুভ ফাংশন ---
def remove():
    dash = '-'
    print(blue + '\n' + dash * 40)
    
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            print(magneto + '\n\tTermux-Lock disabled successfully.')
            print(yellow + "Please restart Termux to confirm the change." + endc)
        except Exception as e:
            print(red + f"\n\tError removing lock file: {e}")
    else:
        print(red + '\n\tYou have already removed your lock')
        
    print(blue + '\n' + dash * 40)
    time.sleep(2)

# --- প্রধান ফাংশন যা .bashrc থেকে কল হবে ---
def termux_main():
    # যদি lock ফাইল থাকে, সরাসরি লকিং মোড চালু হবে
    if os.path.exists(LOCK_FILE):
        lock_login()
        
    # যদি lock ফাইল না থাকে বা লগইন ফেইল করে, সেটআপ মেনু দেখাবে
    else:
        display_banner()
        print(yellow + "\n[i] Lock file not found. Please set up your lock.")
        while True:
            main_menu()
            try:
                choice = int(input(magneto + '\nEnter choice : ' + endc))
                menu = {1: register, 2: remove, 3: lambda: sys.exit()}
                
                if choice in menu:
                    menu[choice]()
                    if choice in [1, 2, 3]: # রেজিস্টার বা রিমুভ বা এক্সিটের পর বের হয়ে যান
                        break
                else:
                    print(red + "Invalid choice.")
            except ValueError:
                print(red + "Invalid input. Please enter a number.")
            except KeyError:
                print(red + "An unexpected error occurred.")


# কোডটি টার্মিনাল থেকে রান করলে
if __name__ == "__main__":
    termux_main()

