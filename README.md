# Course work "Receptik"

## Structure

### receptik-front

This is front-end with Vue.JS.

### receptik-backend

This is back-end with FastAPI.

## How to start

In `docker-compose.yml` you should edit environment variables `JWT_SECRET_KEY` and `JWT_PUBLIC_KEY` for backend_app with f.e. `openssl rand -hex 32`. You can also edit another setting, if you want that.

Than you should write:
```sh
docker-compose up -d
```
This should create and start all containers. At [localhost](http://localhost) you should see this service :-).
