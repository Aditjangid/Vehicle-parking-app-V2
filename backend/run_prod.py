from app_factory import create_app

app = create_app()

if __name__ == '__main__':
    # Run without debug mode to prevent auto-reload during tests
    app.run(debug=False, host='127.0.0.1', port=5000)
