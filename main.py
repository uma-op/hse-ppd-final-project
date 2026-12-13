from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.db.engine import engine
from app.schemas.users import Users

application = FastAPI()


@application.get("/")
async def root():
    new_user = None
    with Session(engine) as session:
        new_user = Users(
            first_name="Arseniy",
            last_name="Bannikov",
            email="bannikovtop@gmail.com",
        )
        session.add(new_user)
        session.commit()

    return {"id": new_user.id}
