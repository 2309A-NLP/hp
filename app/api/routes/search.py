from fastapi import APIRouter, Request, Query
from app.rag.retriever import search as retriever_search
from app.rag.reranker import rerank
from app.core.response import success_response

router = APIRouter(prefix="/search", tags=["search"])

@router.get("")
async def search_api(
    request: Request,
    q: str = Query(..., description="搜索关键词"),
    top_k: int = Query(5, ge=1, le=20),
    use_rerank: bool = Query(True, description="是否启用重排序")
):
    trace_id = getattr(request.state, "trace_id", "")
    
    # 粗选：多召回一些，给精排留余地
    recall_num = top_k * 3 if use_rerank else top_k
    candidates = retriever_search(query=q, top_k=recall_num)
    
    # 精排
    if use_rerank and candidates:
        final_results = rerank(query=q, candidates=candidates, top_n=top_k)
    else:
        final_results = candidates[:top_k]
    
    return success_response(
        data={
            "query": q,
            "use_rerank": use_rerank,
            "results": final_results
        },
        trace_id=trace_id
    )