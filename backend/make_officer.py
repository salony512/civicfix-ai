import sys
from sqlalchemy import select
from app.db import Session, User

with Session() as db:
    user = db.scalar(select(User).where(User.email == sys.argv[1]))
    if not user:
        sys.exit("Register this email first")
    user.role = "officer"
    db.commit()
    print("Done. Log in again.")
