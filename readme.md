## SIH 2025
1. The following Gmail account will be used by our group to use it for Email testing purposes or Gemini API Key. No one will be using their personal email IDs.


    **Email** : darksndsanswel@gmail.com

    **Password** : SIHwin2025@

2. **For Email Integration:** A 16-key sized app password will be used to integrate emails with our website. In order to create/recreate the 16-key app password, follow the steps:

    (i) Go to this webpage : [For 16-key app password](https://support.google.com/mail/answer/185833?hl=en)

    (ii) Sign in with the email ID given above.

    (iii) Click on "**Create and manage your app passwords**".

    (iv) It will ask for authentication code. That will be approved by Pushkar since it is his fake email used for unspeakable stuff. 

    (v) Provide an "**App Name**". It will then show the 16-key password. Save it somewhere on the phone or notepad as it will be used to map the inbox of the mail to be used for testing.

    (vi) ***Note:*** One password will already be created which will be used by our group.

        16-bit App password : xisviughqfoxjbdy

3. **Gemini API Key:** For the API key, everyone will be using the same email ID. If, for any reason, we hit the maximum API calls for this email, here are the steps on how to create your own API key for Gemini (completely free, tested by your kanjoos(hardworking) team member - Swayam):

    (i) Go to this website: [Google Studio for API Key](https://aistudio.google.com/welcome) (Signed in with one email account.)

    (ii) On top right corner, click on "**Create API Key**".

    (iii) Enter the name for your key.

    (iv) Create a cloud project, just down below the name of the key.

    (v) Once done, click on "**Get API key**".

    (vi) Copy the API key and place it somewhere safe in your computer.

***Note:*** **DO NOT SHARE THIS KEY WITH ANYONE ELSE OTHER THAN YOUR TEAMMATES**. Even if you do, please inform that before using someone else's because if the wrong model is used in the code (don't worry the free tier for the model is selected in the code by default "models/gemini-2.0-flash"), they might start charging us which is not very much but just a precaution.

4. **Environment Variable Setup**: Download Python 3.13. In order to create the environment variable, follow the steps:

    (i) After cloning the project, open the VS Code terminal. (Ctrl + Shift + ~)

    (ii) Enter the root directory. Then, type : ```python -m venv <your_env_var_name>```. For e.g.: ```python -m venv .env13```

    (iii) Change your directory to the .env variable: cd <your_env_var_name>.

    (iv) Then, in the VS Code terminal, type: ./Scripts/activate

    (v) This will activate your environment variable. To check, notice your .env variable will appear in a distinct colour at the start of the terminal's current directory in VS Code.

5. **Install packages and dependencies**: A "requirements.txt" is provided containing all the packages. To install them all at once, type: ```pip install -r .\requirements.txt```. If all the packages are still not installed, check which ones are not and manually install them.

6. A **.env** file will need to be creates in the root folder. Add a file named ".env". It will appear with a distinct icon in the folder on the left panel. This file will contain all the API Keys, Email and the 16-key App password. Copy paste this text and fill in the fields.

```
GEMINI_API_KEY=<api_key>
IMAP_SERVER="imap.gmail.com"
EMAIL_USER="<email_id_provided>"
EMAIL_PASS="<16_key_password>"
```

***Note:*** IMAP_SERVER value remains the same remains the same for all.

7. To run the app, stay on root folder and type: ```uvicorn app:app --reload``` on the terminal to run it.

### Progress
- [x] Fetching emails and generating summaries
- [x] Load new or unseen emails on startup
- [x] Processes PDFs (.pdf), Word (.docx) or Text (.txt) files
- [x] Processes scanned documents using EasyOCR
- [x] Swapped EasyOCR with teserract, works when deployed
- [x] Project is pushed onto docker for running 

### Issues
- [x] EasyOCR is very slow - requires GPU for fast but when deployed GPU is not available - so some kind of preprocessing is required.
- [ ] Processing on Docker Server is slow to response while its running well n fast on local, need alternative server approach.
- [ ] Search option is not working properly.
- [ ] "Normal" or "Urgent" tagging for mails is being done by Gemini model - not accurate - need for a binary classifier.

### Features Yet To Be Built 
- [ ] Needs to be deployed
- [ ] Login/Authentication
- [ ] Role based access control (RBAC) based on Logged In user's designation
- [ ] Single Administrator role mapping
- [ ] Integrating the same for WhatsApp and Telegram
- [ ] UI needs to be refined


