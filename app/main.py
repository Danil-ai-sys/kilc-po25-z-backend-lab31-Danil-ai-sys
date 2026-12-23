from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.routers import auth, bids, live, lots, users

app = FastAPI(title=settings.app_name)


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Conflict with existing data"})


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(lots.router)
app.include_router(bids.router)
app.include_router(live.router)


@app.get("/health")
def health():
    return {"status": "ok"}
