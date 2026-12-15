import hmac
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or your site
    allow_methods=["*"],
    allow_headers=["*"],
)

# The key comes from the environment, never from the code. Fail at startup if it is missing.
API_KEY = os.environ.get("API_KEY")
if not API_KEY:
    raise RuntimeError("Set the API_KEY environment variable before starting the API.")

@app.middleware("http")
async def check_api_key(request, call_next):
    key = request.headers.get("X-API-KEY", "")
    if not hmac.compare_digest(key.encode(), API_KEY.encode()):
        return JSONResponse(status_code=401, content={"error": "Unauthorized"})
    return await call_next(request)

# Root endpoint
@app.get("/welcome")
def welcome():
    return {"message": "Welcome to my FastAPI app!"}

# Example GET API with a parameter
@app.get("/user")
def user_profile():
    return {
        "name": "Sanjay Kumar",
        "Channel": "Applied With AI - Tamil",
        "Website": "https://www.appliedwithai.in",
        "LinkedIn":"https://www.linkedin.com/in/sanjayssn/"
    }


@app.get("/user/{user_id}")
def user_profile_by_id(user_id: int):
    if(user_id == 1):
        return {
            "name": "Sanjay Kumar",
            "Channel": "Applied With AI - Tamil",
            "Website": "https://www.appliedwithai.in",
            "LinkedIn":"https://www.linkedin.com/in/sanjayssn/"
        }
    else:
        return {
            "name": "John"+str(user_id),
            "Channel": "Applied With AI - English",
            "Website": "https://www.appliedwithai.in",
            "LinkedIn":"https://www.linkedin.com/in/sanjayssn/"
        }

class User(BaseModel):
    name: str
    age: int
    email: str

users = []

@app.post("/users")
def create_user(user: User):
    users.append(user.dict())
    return {"message": "User added successfully", "total_users": len(users)}
