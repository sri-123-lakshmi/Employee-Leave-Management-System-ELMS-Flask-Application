import os
import sys

# Add the project directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'leave_management')))

from leave_management.app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() in ['true', '1', 'yes']
    
    print(f"\n🚀 Employee Leave Management System (ELMS) is starting...")
    print(f"📍 Running on: http://127.0.0.1:{port}")
    print(f"🔧 Debug mode: {debug}")
    print(f"\n👥 Default Login Credentials:")
    print(f"   Admin: admin / admin123")
    print(f"   Manager: manager / manager123") 
    print(f"   Employee: employee / employee123")
    print(f"\n📚 Access the application at: http://127.0.0.1:{port}")
    print("-" * 50)
    
    app.run(debug=debug, host='0.0.0.0', port=port)
