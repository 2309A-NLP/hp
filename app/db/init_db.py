from app.db.base import Base
from app.db.session import engine
from app.db.models import Role, Document, Conversation, Message

def init_database():
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")

if __name__ == "__main__":
    init_database()