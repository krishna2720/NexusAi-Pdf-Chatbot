from fastapi import APIRouter
from fastapi import HTTPException

from app.schemas.ask_schema import AskRequest
from app.services.rag import answer_question
from app.services.vector_store import has_documents

router = APIRouter()

@router.post("/ask")
def ask_question(request_data: AskRequest):
    try:
        question = request_data.question.strip()

        if question == "":
            raise HTTPException(
                status_code=400,
                detail="Please type a question."
            )

        pdf_is_ready = has_documents()
        if not pdf_is_ready:
            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF first. I can only answer from an uploaded PDF."
            )
        result = answer_question(question)
        return {
            "success": True,
            "answer": result["answer"],
            "pages": result["pages"]
        }
    except HTTPException as http_error:
        raise http_error
    except Exception as error:
        print("Ask error:", error)
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while answering your question."
        )
