## Homework 3 — Django ORM

The project includes 50 Django ORM queries covering filtering,
relationships, aggregation, annotations, database functions,
bulk updates, query optimization and subqueries.

### Running all queries

```bash
python manage.py queries
```

Queries 40–44 are excluded becuse they modify database data.

### Running a specific query

```bash
python manage.py queries --number 31
```

### Displaying SQL

```bash
python manage.py queries --number 6 --sql
```

### Example output

```text
#31 categories_with_post_count — 1 SQL queries
  Python {'post_count': 16}
  Django {'post_count': 11}
  (8 rows)
```

### Resetting test data

```bash
python manage.py seed --clear
```

The seed cmmand generates realistic creationand update dates
for posts and comments.


## Homework 4 - REST API

The project provides a REST API for user authentication,
blog posts, categories, tags and comments.

The API uses Django REST Framework and JWT authentication.

### API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/auths/v1/users/register | Public |
| POST | /api/auths/v1/users/login | Public |
| POST | /api/auths/v1/token/refresh | Public |
| GET | /api/auths/v1/users/me | Authenticated |
| PATCH | /api/auths/v1/users/me | Authenticated |
| GET | /api/blog/v1/categories | Public |
| GET | /api/blog/v1/tags | Public |
| GET | /api/blog/v1/posts | Public |
| POST | /api/blog/v1/posts | Authenticated |
| GET | /api/blog/v1/posts/{id} | Public for published posts |
| PATCH | /api/blog/v1/posts/{id} | Author |
| DELETE | /api/blog/v1/posts/{id} | Author or staff |
| GET | /api/blog/v1/posts/{id}/comments | Public |
| POST | /api/blog/v1/posts/{id}/comments | Authenticated |

Draft posts are only accessible to their authors.
Comments are available only for published posts.

### JWT Authentication

Register a user by sending email, first name,
last name and password to the register endpoint.

Log in using the user's email and password.

The response headers contain:

- X-Access-Token
- X-Refresh-Token

Use the access token in the Authorization header:

```text
Authorization: Bearer <access_token>
```

The access token expires after 15 minutes.
The refresh token expires after one day.

Use the token refresh endpoint to obtain
a new access token.

### Pagination and Filtering

Posts are paginated with 10 items per page.

Examples:

```text
/api/blog/v1/posts?page=2
/api/blog/v1/posts?category=django
```

### Redis

Redis is used for caching categories and tags
and as a message broker for Celery.

Start Redis:

```bash
docker run -d --name blog-redis -p 127.0.0.1:6379:6379 redis:7
```

Check Redis connection:

```bash
docker exec -it blog-redis redis-cli ping
```

Add the following environment variable:

```env
BLOG_REDIS_URL=redis://localhost:6379/0
```

Categories and tags are cached for 600 seconds.

### Celery

Celery sends an email to the post author
when another user creates a comment.

Start the Celery worker on Windows:

```bash
celery -A settings worker --loglevel=info --pool=solo
```

Emails are printed to the console using
Django's console email backend.

### Running the Project

Install dependencies:

```bash
pip install -r requirements/dev.txt
```

Apply migrations:

```bash
python manage.py migrate
```

Generate test data:

```bash
python manage.py seed
```

Start Django:

```bash
python manage.py runserver
```

### Postman Collection

The Postman collection is available at:

docs/KBTU-DJANGO-FRAMEWORK Blog API.postman_collection.json