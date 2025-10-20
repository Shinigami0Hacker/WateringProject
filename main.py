from fastapi import FastAPI, Request, Depends, HTTPException, status, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, time, timedelta
import os
from passlib.context import CryptContext
from jose import JWTError, jwt
from itsdangerous import URLSafeTimedSerializer
from sample_data import sample_data
from database import (
    get_db, init_db, get_current_system_status, update_system_status,
    PumpingHistory, WateringHistory, WateringSchedule, SystemStatus
)
from sqlalchemy.orm import Session

app = FastAPI(title="Smart Farm Control System", version="1.0.0")

# Initialize database
init_db()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Authentication Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 2

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


DEFAULT_USERNAME = "vanthao@210568"
DEFAULT_PASSWORD = "Th@o1thinh"

# Data models
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class WateringRequest(BaseModel):
    action: str

class PumpingRequest(BaseModel):
    action: str

class ScheduleRequest(BaseModel):
    watering_time: str
    excluded_dates: List[str]

class ScheduleResponse(BaseModel):
    has_schedule: bool
    watering_time: Optional[str]
    excluded_dates: List[str]

current_schedule = {
    "watering_time": None,
    "excluded_dates": []
}

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    try:
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    except Exception as e:
        print(f"Token creation failed: {e}")
        return None

def verify_token(token: str) -> Optional[str]:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        return username
    except JWTError as e:
        print(f"JWT verification error: {e}")
        return None
    except Exception as e:
        print(f"Token verification error: {e}")
        return None

def authenticate_user(username: str, password: str) -> bool:
    """Authenticate a user with username and password"""
    # In production, this should check against a database
    if username == DEFAULT_USERNAME and password == DEFAULT_PASSWORD:
        return True
    return False

async def get_current_user(request: Request):
    """Get the current authenticated user from cookie"""
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    username = verify_token(token)
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return username

def check_auth_cookie(request: Request) -> bool:
    """Check if user is authenticated via cookie"""
    token = request.cookies.get("access_token")
    if not token:
        return False
    try:
        username = verify_token(token)
        return username is not None
    except Exception as e:
        print(f"Token verification failed: {e}")
        return False

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main dashboard page or redirect to login"""
    if not check_auth_cookie(request):
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Serve the login page"""
    if check_auth_cookie(request):
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/api/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, response: Response):
    """Authenticate user and return access token"""
    if not authenticate_user(login_data.username, login_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    access_token = create_access_token(
        data={"sub": login_data.username}, expires_delta=access_token_expires
    )
    
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create access token"
        )
    
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,  # 2 days in seconds
        httponly=True,
        secure=False,
        samesite="lax"
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )

@app.post("/api/logout")
async def logout(response: Response):
    """Logout user by clearing the cookie"""
    response.delete_cookie(key="access_token")
    return {"message": "Successfully logged out"}

@app.get("/api/me")
async def get_current_user_info(current_user: str = Depends(get_current_user)):
    """Get current user information"""
    return {"username": current_user}

@app.get("/api/debug/auth")
async def debug_auth(request: Request):
    """Debug endpoint to check authentication status"""
    token = request.cookies.get("access_token")
    return {
        "has_token": token is not None,
        "token_preview": token[:20] + "..." if token else None,
        "is_authenticated": check_auth_cookie(request)
    }

@app.get("/api/dashboard")
async def get_dashboard_data(current_user: str = Depends(get_current_user)):
    """Get dashboard data including system status and water level"""
    return sample_data.get_dashboard_data()

@app.get("/api/dashboard/heatmap")
async def get_heatmap_data(current_user: str = Depends(get_current_user)):
    """Get watering activity heatmap data"""
    return sample_data.generate_watering_heatmap_data(30)

@app.get("/api/dashboard/historical")
async def get_historical_data(days: int = 7, current_user: str = Depends(get_current_user)):
    """Get historical data for charts and trends"""
    return sample_data.get_historical_data(days)

@app.get("/api/pumping/history")
async def get_pumping_history(limit: int = 50, current_user: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get pumping history records"""
    records = db.query(PumpingHistory).order_by(PumpingHistory.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": record.id,
            "action": record.action,
            "timestamp": record.timestamp.isoformat(),
            "duration_minutes": record.duration_minutes,
            "water_level_before": record.water_level_before,
            "water_level_after": record.water_level_after,
            "notes": record.notes,
            "created_at": record.created_at.isoformat()
        }
        for record in records
    ]

@app.get("/api/watering/history")
async def get_watering_history(limit: int = 50, current_user: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get watering history records"""
    records = db.query(WateringHistory).order_by(WateringHistory.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": record.id,
            "action": record.action,
            "timestamp": record.timestamp.isoformat(),
            "duration_minutes": record.duration_minutes,
            "water_level_before": record.water_level_before,
            "water_level_after": record.water_level_after,
            "notes": record.notes,
            "created_at": record.created_at.isoformat()
        }
        for record in records
    ]

@app.post("/api/watering")
async def control_watering(watering_request: WateringRequest, current_user: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """Control watering system"""
    if watering_request.action == "start":
        # Get current system status
        system_status = get_current_system_status(db)
        # Record watering start in history
        watering_record = WateringHistory (
            action="start",
            water_level_before=system_status.water_level,
            notes=f"Started by user: {current_user}"
        )
        db.add(watering_record)
        
        # Update system status
        update_system_status(db, watering_active=True)
        
        # Update sample data for dashboard
        sample_data.simulate_watering_toggle()
        
        db.commit()
        return {"status": "success", "message": "Watering started"}
    elif watering_request.action == "stop":
        # Get current system status
        system_status = get_current_system_status(db)
        
        # Record watering stop in history
        watering_record = WateringHistory(
            action="stop",
            water_level_before=system_status.water_level,
            notes=f"Stopped by user: {current_user}"
        )
        db.add(watering_record)
        
        # Update system status
        update_system_status(db, watering_active=False)
        
        # Update sample data for dashboard
        sample_data.simulate_watering_toggle()
        
        db.commit()
        return {"status": "success", "message": "Watering stopped"}
    else:
        return {"status": "error", "message": "Invalid action"}

@app.post("/api/pumping")
async def control_pumping(pumping_request: PumpingRequest, current_user: str = Depends(get_current_user), db: Session = Depends(get_db)):
    """Control pumping system"""
    if pumping_request.action == "start":
        # Get current system status
        system_status = get_current_system_status(db)
        
        # Record pumping start in history
        pumping_record = PumpingHistory(
            action="start",
            water_level_before=system_status.water_level,
            notes=f"Started by user: {current_user}"
        )
        db.add(pumping_record)
        
        # Update system status
        update_system_status(db, pumping_active=True)
        
        # Update sample data for dashboard
        sample_data.simulate_pumping_toggle()
        
        db.commit()
        return {"status": "success", "message": "Pumping started"}
    elif pumping_request.action == "stop":
        # Get current system status
        system_status = get_current_system_status(db)
        
        # Record pumping stop in history
        pumping_record = PumpingHistory(
            action="stop",
            water_level_before=system_status.water_level,
            notes=f"Stopped by user: {current_user}"
        )
        db.add(pumping_record)
        
        # Update system status
        update_system_status(db, pumping_active=False)
        
        # Update sample data for dashboard
        sample_data.simulate_pumping_toggle()
        
        db.commit()
        return {"status": "success", "message": "Pumping stopped"}
    else:
        return {"status": "error", "message": "Invalid action"}

@app.get("/api/schedule", response_model=ScheduleResponse)
async def get_schedule(current_user: str = Depends(get_current_user)):
    """Get current watering schedule"""
    return ScheduleResponse(
        has_schedule=current_schedule["watering_time"] is not None,
        watering_time=current_schedule["watering_time"],
        excluded_dates=current_schedule["excluded_dates"]
    )

@app.post("/api/schedule")
async def set_schedule(schedule_request: ScheduleRequest, current_user: str = Depends(get_current_user)):
    """Set watering schedule"""
    global current_schedule
    current_schedule["watering_time"] = schedule_request.watering_time
    current_schedule["excluded_dates"] = schedule_request.excluded_dates
    
    return {"status": "success", "message": "Schedule updated"}

@app.delete("/api/schedule")
async def delete_schedule(current_user: str = Depends(get_current_user)):
    """Delete current watering schedule"""
    global current_schedule
    current_schedule["watering_time"] = None
    current_schedule["excluded_dates"] = []
    return {"status": "success", "message": "Schedule deleted"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
