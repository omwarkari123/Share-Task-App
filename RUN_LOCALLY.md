# RUN LOCALLY

## Step 1: Set Up a Virtual Environment

1. **Install virtualenv** if you haven't already:
   ```bash
   pip install virtualenv
   ```

2. **Create a virtual environment** in the project directory:
   ```bash
   virtualenv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS and Linux:
     ```bash
     source venv/bin/activate
     ```

## Step 2: Install Dependencies

Make sure your virtual environment is activated, then run:
```bash
pip install -r requirements.txt
```

## Step 3: Configure Environment Variables

Create a `.env` file in the root of the project and add the necessary environment variables. For example:
```
DATABASE_URL=your_database_url
SECRET_KEY=your_secret_key
DEBUG=True
```

## Step 4: Run Database Migrations

```bash
python manage.py migrate
```

## Step 5: Start the Development Server

Run the following command to start the server on port 8000:
```bash
python manage.py runserver 8000
```

You should now be able to access the application at `http://127.0.0.1:8000/`.

## Additional Notes

- Make sure that your database server is running.
- Check the `requirements.txt` file for any additional dependencies that may be needed.