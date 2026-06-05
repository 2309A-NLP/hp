"""
测试：角色配置与知识库隔离
验证每个角色有独立 kb_id，检索不会串库。
"""

import sys
import os
import pytest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.config import ROLES, get_role, list_roles


class TestRoleConfig:
    def test_four_roles_exist(self):
        assert len(ROLES) == 4

    def test_roles_have_required_fields(self):
        for role in ROLES.values():
            assert role.role_id
            assert role.name
            assert role.system_prompt
            assert role.kb_id

    def test_each_role_has_unique_kb_id(self):
        kb_ids = [r.kb_id for r in ROLES.values()]
        assert len(kb_ids) == len(set(kb_ids))

    def test_get_role_valid(self):
        role = get_role("mentor")
        assert role.name == "AI 项目导师"
        assert role.kb_id == "kb_mentor"

    def test_get_role_invalid(self):
        with pytest.raises(ValueError, match="未知角色"):
            get_role("nonexistent")

    def test_list_roles_returns_list(self):
        roles = list_roles()
        assert isinstance(roles, list)
        assert len(roles) == 4


class TestRoleIsolation:
    """知识库隔离测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from app.embedding import MockEmbedder
        from app.vector_store import FAISSVectorStore

        self.embedder = MockEmbedder(dim=128)
        self.store = FAISSVectorStore(dim=128)

        mentor_texts = ["项目管理五大过程组", "敏捷开发 Scrum 框架", "技术方案评审要点"]
        self.store.add(mentor_texts, self.embedder.encode(mentor_texts), kb_id="kb_mentor")

        interview_texts = ["STAR 方法论详解", "行为面试常见问题", "技术面试算法题技巧"]
        self.store.add(interview_texts, self.embedder.encode(interview_texts), kb_id="kb_interview")

        legal_texts = ["劳动合同法第三十八条", "知识产权保护条例", "数据安全法要点"]
        self.store.add(legal_texts, self.embedder.encode(legal_texts), kb_id="kb_legal")

    def test_mentor_search_only_returns_mentor_docs(self):
        results = self.store.search(self.embedder.encode("项目管理"), kb_id="kb_mentor", top_k=5)
        assert len(results) > 0
        for r in results:
            assert r.text in ["项目管理五大过程组", "敏捷开发 Scrum 框架", "技术方案评审要点"]

    def test_interview_search_does_not_return_mentor_docs(self):
        results = self.store.search(self.embedder.encode("项目管理"), kb_id="kb_interview", top_k=5)
        for r in results:
            assert r.text not in ["项目管理五大过程组", "敏捷开发 Scrum 框架", "技术方案评审要点"]

    def test_legal_search_only_returns_legal_docs(self):
        results = self.store.search(self.embedder.encode("法律"), kb_id="kb_legal", top_k=5)
        assert len(results) > 0
        for r in results:
            assert r.text in ["劳动合同法第三十八条", "知识产权保护条例", "数据安全法要点"]

    def test_count_per_kb(self):
        assert self.store.count("kb_mentor") == 3
        assert self.store.count("kb_interview") == 3
        assert self.store.count("kb_legal") == 3

    def test_delete_kb(self):
        removed = self.store.delete_kb("kb_mentor")
        assert removed == 3
        assert self.store.count("kb_mentor") == 0
        assert self.store.count("kb_interview") == 3
