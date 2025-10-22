from app import app
import startup_tasks

# Run startup tasks when application initializes
startup_tasks.run_startup_tasks()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
