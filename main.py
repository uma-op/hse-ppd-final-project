from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.db.engine import engine
from app.schemas.users import User

application = FastAPI()


@application.get("/")
async def root():
    new_user_id = None
    with Session(engine) as session:
        new_user = User(
            first_name="Arseniy",
            last_name="Bannikov",
            email="bannikovtop@gmail.com",
        )
        session.add(new_user)
        session.commit()

        new_user_id = new_user.id

    return {"id": new_user_id}
