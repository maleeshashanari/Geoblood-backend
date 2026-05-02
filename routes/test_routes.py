from fastapi import APIRouter
from database import db

# Router එකක් හදාගන්නවා
router = APIRouter()


@router.get("/test-db")
def test_database_insert():
    try:
        # 'test_collection' කියන එකට නිකම් දත්තයක් දාලා බලමු
        result = db.test_collection.insert_one({
            "message": "GeoBlood Team Rocking!",
            "status": "success"
        })

        return {
            "message": "නියමයි! Database එකට Data ගියා.",
            "inserted_id": str(result.inserted_id)
        }
    except Exception as e:
        return {"error": str(e)}