# Ballotix

Ballotix is a modern, web-based online voting and event management system designed to simplify the process of organizing, managing, and conducting digital elections or voting events with role-based access control.

## Objectives
- Digitize the Voting Process
- Ensure Fairness Through Time-Based and Status Validation
- Provide Secure Role-Based Administrative Control
- Enhance Transparency and Centralized Event Management

## Features

### User Features
- **Secure Authentication**: Easy registration and login system  
- **Browse Nominees**: Explore nominees across different categories  
- **Live Rankings**: View real-time voting results and rankings  
- **Single Vote Policy**: Cast only one vote per category to ensure fairness  
- **Certificate Download**: Download certificates for winning or participation  

### Admin Features
- **Admin Dashboard**: Centralized control panel with event calendar  
- **Event Management**: Create, update, and manage events  
- **Category Management**: Organize and manage event categories  
- **Nominee Management**: Add, update, and manage nominees  
- **Real-Time Analytics**: Monitor live voting results and insights  
- **Approval Submission**: Submit events for super admin approval  

### Super Admin Features
- **Super Admin Dashboard**: Full system control with calendar overview  
- **Event Approval System**: Review, approve, or reject admin-created events  
- **Admin Account Management**: Create and manage admin accounts  
- **Global Monitoring**: Track all events and voting activity in real time  
- **User Voting History**: View and analyze user voting behavior  

## Tech Stack

- **Backend**: Django
- **Database**: SQLite
- **Frontend**: HTML, CSS, JavaScript (Bootstrap 5)
- **Python**: 3.13+

## Project Members

| Name | Role |
|------|------|
| Ingyin Phyu | Leader |
| Shwe Yamin | Member |
| May Me Wai Zin | Member |
| Khin Chaw Thant | Member |
| Kalayar Lin Mon | Member |

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Ballotix
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
cd Ballotix
python manage.py migrate
```

5. Create initial data (groups and superuser):
```bash
python manage.py setup_initial_data
```

Or run in Django shell:
```python
from django.contrib.auth.models import User, Group

Group.objects.get_or_create(name="SuperAdmin")
Group.objects.get_or_create(name="Admin")
Group.objects.get_or_create(name="User")

user = User.objects.create_user(username='SuperAdmin', email='superadmin@gmail.com', password='superadmin123')
user.groups.add(Group.objects.get(name='SuperAdmin'))
```

6. Run development server:
```bash
python manage.py runserver
```

7. Access the application at `http://127.0.0.1:8000/`

## Default SuperAdmin Credentials
- Username: `SuperAdmin`
- Email: `superadmin@gmail.com`
- Password: `superadmin123`

## Project Structure

```
Ballotix/
├── accounts/          # User authentication, profiles, RBAC
├── events/            # Event management
├── categories/        # Voting categories
├── nominees/          # Nominee management
├── voting/            # Voting logic and results
├── certificates/      # Certificate generation
├── templates/         # HTML templates
├── static/            # Static files (CSS, JS, images)
└── media/             # User-uploaded files
```

## License

This project is open-sourced software.
