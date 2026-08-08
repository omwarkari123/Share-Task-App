# FIXES.md

## Critical Bugs in ShareTask-App Django Application

This document outlines the critical bugs found and fixed in the ShareTask-App project, along with setup instructions and environment variable requirements.

### 1. IndentationError in settings.py
- **Issue**: IndentationError on line 453 in the logging configuration of `settings.py`.
- **Resolution**: Corrected the indentation to ensure the logging configuration is properly structured.

### 2. Duplicate Definitions
- **Issue**: Duplicate definitions for `SIMPLE_JWT`, `REST_FRAMEWORK`, and `TEMPLATES` found in `settings.py`.
- **Resolution**: Removed duplicate entries to prevent configuration conflicts.

### 3. Hardcoded Sensitive Credentials
- **Issue**: Sensitive information such as email passwords, Google OAuth secrets, and PayPal keys were hardcoded in various files.
- **Resolution**: Replaced hardcoded values with environment variables. Added usage instructions for environment variable setup.

### 4. Corrupted requirements.txt File
- **Issue**: The `todolist/requirements.txt` file was corrupted and could not be parsed.
- **Resolution**: Refactored and regenerated the `requirements.txt` file to include necessary libraries and dependencies.

### 5. Missing Static Files Directory Handling
- **Issue**: The application did not handle static files directory, leading to missing static assets.
- **Resolution**: Added logic in the `settings.py` to properly manage static files directory.

### 6. Conflicting USE_TZ Settings
- **Issue**: Conflicts in the `USE_TZ` settings leading to datetime inconsistencies.
- **Resolution**: Reviewed and standardized the `USE_TZ` settings across the application.


## Setup Instructions

1. Clone the repository:
   ```bash
   git clone https://github.com/omwarkri/ShareTask-App.git
   cd ShareTask-App
   ```

2. Install dependencies:
   ```bash
   pip install -r todolist/requirements.txt
   ```

3. Set up environment variables:
   Create a `.env` file in the root directory with the following variables:
   - `EMAIL_HOST_USER=your_email@example.com`
   - `EMAIL_HOST_PASSWORD=your_email_password`
   - `GOOGLE_OAUTH_SECRET=your_google_oauth_secret`
   - `PAYPAL_KEY=your_paypal_key`

4. Run migrations and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Conclusion

By addressing these critical bugs, the ShareTask-App Django application is more secure and reliable. Please ensure that all necessary environment variables are properly set before deploying the application.