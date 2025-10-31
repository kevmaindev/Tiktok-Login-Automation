import os
import sys
from camoufox.sync_api import Camoufox
from dotenv import load_dotenv

load_dotenv()

main_folder = os.getcwd()

Base_url = 'https://www.tiktok.com'

TK_USERNAME = os.getenv('TK_USERNAME')
TK_PASSWORD = os.getenv('TK_PASSWORD')

storage_dir = os.path.join('SESSIONS','StorageCookies')
os.makedirs(storage_dir,exist_ok=True)

storage = os.path.join(main_folder,storage_dir,f'{TK_USERNAME}.json')

def route_intercept(route, request):
    if request.resource_type == "image" or any(ext in request.url.lower() for ext in [".png", ".jpg", ".jpeg"]):
        route.abort()
        return
    if request.resource_type == "media" or any(ext in request.url.lower() for ext in [".mp4", ".webm", ".avi"]):
        route.abort()
        return
    
    route.continue_() 

with Camoufox(os=["windows", "macos", "linux"],humanize=2.0,locale="en-US") as browser:
    try:
        if os.path.isfile(storage):
            print('logging in with session')
            print('\n')

            page = browser.new_page(storage_state=storage)
            page.route("**/*", route_intercept)
            page.goto(Base_url,timeout=0)
            page.wait_for_timeout(5000)
            leftside_login_btn = page.locator('button.css-18fmjv5-StyledLeftSidePrimaryButtonRedesign')
            if leftside_login_btn.is_visible():
                print('Please Login again')
                os.remove(storage)
            else:
               print('logged in with session')
        else:
            page = browser.new_page()
            page.route("**/*", route_intercept)
            page.wait_for_timeout(5000)
            page.goto(Base_url,timeout=0)
            page.wait_for_timeout(10000)
            print('logging in\n')
            leftside_login_btn = page.locator('button.css-18fmjv5-StyledLeftSidePrimaryButtonRedesign')
            topright_login_btn = page.locator('#top-right-action-bar-login-button')
            if topright_login_btn.is_visible():
                topright_login_btn.click()
            else:
                leftside_login_btn.click()
            page.wait_for_timeout(2000)
            page.locator("//div[text()='Use phone / email / username']").click()
            page.wait_for_timeout(3000)
            page.locator("//a[text()='Log in with email or username']").click()
            page.wait_for_timeout(3000)
            page.locator("input[name='username']").click()
            page.keyboard.type(TK_USERNAME,delay=200)
            page.wait_for_timeout(1600)
            print('Entered username')
            page.get_by_placeholder('Password').click()
            page.keyboard.type(TK_PASSWORD,delay=200)
            page.wait_for_timeout(1000)
            print('Entered password')
            page.wait_for_timeout(3000)
            page.locator('button[data-e2e="login-button"]').click()
            print('\nPlease solve the captcha if the window appears')
            page.wait_for_timeout(50000)
            print('\nlogged in')
            page.context.storage_state(path=storage)
            print('Saved your login state details\n')
        

        page.wait_for_timeout(20000)
        
        # ---------------------
        page.close()

    except Exception as e:
        print(f'Error occured : {e}')
    except KeyboardInterrupt :
       print("\nOperation cancelled by user")
       sys.exit(1)