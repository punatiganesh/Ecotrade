from app import app, db, Notification
import datetime

def check_notifs():
    with app.app_context():
        notifs = Notification.query.all()
        print(f"Total notifications: {len(notifs)}")
        for n in notifs:
            if n.created_at is None:
                print(f"ID: {n.id} has created_at as None! Message: {n.message}")
            else:
                pass # print(f"ID: {n.id}, CreatedAt: {n.created_at}")

        # Fix any None created_at
        none_count = Notification.query.filter(Notification.created_at == None).count()
        if none_count > 0:
            print(f"Updating {none_count} notifications with None created_at...")
            Notification.query.filter(Notification.created_at == None).update({Notification.created_at: datetime.datetime.utcnow()})
            db.session.commit()
            print("Done.")
        else:
            print("No NULL created_at found via SQLAlchemy.")

if __name__ == "__main__":
    check_notifs()
