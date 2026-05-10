import subprocess as sp
import os
import json

command = "termux-fingerprint"
os.system("clear")

def auth():
    print("=" * 50)
    print("||" + " "*13 + "Authenticating Users" + " "*13 + "||")
    print("=" * 50)
    out = sp.check_output(command).decode('utf-8')
    t = json.loads(out)
    
    print(f"ERROR: {t['errors']}")
    print(f"Failed Attempts: {t['failed_attempts']}")
    print(f"Authentication Result: {t['auth_result']}")
    
    if t['auth_result'] != "AUTH_RESULT_SUCCESS":
        print("\nAuthentication failed, incorrect fingerprint\n")
        exit()

    elif t['failed_attempts'] >= 5:
        print(f"\nAuthentication Failed {t['failed_attempts']} > 5\n")
        exit()
    
    elif t['errors'] != []:
        print("\nError occured, please try later!\n")
        exit()
        
    else:
        print("\nAuthentication was succesful")
        os.system("sleep 5s")
        os.system("clear")

if __name__ == "__main__":
    auth()