# One Stop Personalized Career Advisor

## 1. Project Overview

One Stop Personalized Career Advisor is a web-based career guidance application developed using Flask and SQLite.

The system helps students create their profile, take a career aptitude test, receive personalized career recommendations, explore colleges and scholarships, view job opportunities, and follow a career roadmap.

## 2. Technologies Used

### Frontend
- HTML
- CSS
- JavaScript
- Bootstrap

### Backend
- Python
- Flask

### Database
- SQLite

## 3. Main Features

- User Registration and Login
- Password Hashing
- User Profile Management
- Create Profile
- View Profile
- Update Profile
- Delete Profile
- Career Aptitude Test
- Personalized Career Recommendations
- College Search
- Scholarship Information
- Job Search and Filtering
- Career Roadmap
- Contact Form
- REST API

## 4. CRUD Operations

The application supports complete CRUD operations for user profiles.

| Operation | Method | Endpoint |
|---|---|---|
| Create | POST | `/api/profile` |
| Read | GET | `/api/profile` |
| Update | PUT | `/api/profile` |
| Delete | DELETE | `/api/profile` |

## 5. Validation

Backend validation is implemented for the profile REST API.

The system validates:

- Age is required
- Age must be a number
- Age must be between 1 and 100
- Education level is required
- Stream is required
- Skills are required

## 6. Error Handling

The application handles common errors using HTTP status codes.

- `200` - Successful request
- `201` - Profile created successfully
- `400` - Invalid request or missing data
- `404` - Profile or endpoint not found
- `409` - Profile already exists
- `500` - Internal server error

## 7. Database Tables

The SQLite database contains the following tables:

- users
- profiles
- career_test_results
- colleges
- scholarships
- jobs
- contact_messages

## 8. Project Structure

```text
One_stop_personalized_career_advisor/
│
├── database/
│   └── career_advisor.db
│
├── static/
│
├── templates/
│
├── app.py
├── README.md
└── requirements.txt