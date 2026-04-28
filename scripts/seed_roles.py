import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.db.models import Role


def seed_roles():
    db = SessionLocal()

    existing = db.query(Role).filter(Role.type == "psychologist").first()

    if existing:
        print("心理咨询师已存在，跳过。")
        db.close()
        return

    role = Role(
        name="心理咨询师",
        type="psychologist",
        description="专业的心理咨询师，提供心理健康支持和专业建议。",
        system_prompt_path="app/prompts/psychologist.txt",
        kb_id="kb_psychology"
    )

    db.add(role)
    db.commit()
    print("✅ 心理咨询师插入成功！")
    db.close()


if __name__ == "__main__":
    seed_roles()