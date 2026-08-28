import os
import sys
import json
from datetime import datetime, timedelta

# Adjust Python path to load app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.core import security
from app.db.session import SessionLocal, engine, Base
from app.models.models import User, Document, OCRResult, Translation, SearchLog

def seed_database():
    print("Creating tables if not exist...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if users already exist
        admin_user = db.query(User).filter(User.email == "admin@docreader.com").first()
        if admin_user:
            print("Database already seeded. Skipping.")
            return

        print("Seeding database with sample users...")
        
        # 1. Create Admin User
        admin = User(
            email="admin@docreader.com",
            full_name="Administrator",
            hashed_password=security.get_password_hash("adminpassword"),
            is_superuser=True,
            is_active=True
        )
        db.add(admin)
        
        # 2. Create Regular User
        user = User(
            email="user@docreader.com",
            full_name="Naveen Kumar",
            hashed_password=security.get_password_hash("userpassword"),
            is_superuser=False,
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(admin)
        db.refresh(user)
        
        print("Creating mock documents and OCR results...")
        
        mock_docs_data = [
            {
                "filename": "invoice_amazon_cloud.pdf",
                "file_type": "application/pdf",
                "file_size": 245000,
                "text": "AMAZON WEB SERVICES INVOICE\nInvoice Number: AWS-2026-98721\nDate: 2026-05-12\nBill To: Naveen Kumar, Bangalore, Karnataka\nTotal Amount Due: $142.50\nPayment Method: Credit Card ending in 4321\nServices: EC2 Compute Instance, S3 Simple Storage, RDS PostgreSQL database.",
                "lang": "en",
                "conf": "99.4%",
                "class": "Invoice",
                "entities": {
                    "emails": ["billing@aws.amazon.com"],
                    "phones": ["+1-800-555-0199"],
                    "dates": ["2026-05-12"],
                    "names": ["Naveen Kumar"],
                    "addresses": ["Bangalore, Karnataka"],
                    "currency": ["$142.50"]
                },
                "trans": [
                    {"lang": "ta", "text": "அமேசான் வலை சேவைகள் விலைப்பட்டியல்\nவிலைப்பட்டியல் எண்: AWS-2026-98721\nதேதி: 2026-05-12\nஇதற்கு பில்: நவீன் குமார், பெங்களூரு, கர்நாடகா\nமொத்த செலுத்த வேண்டிய தொகை: $142.50\nபணம் செலுத்தும் முறை: கிரெடிட் கார்டு 4321 இல் முடிகிறது"},
                    {"lang": "hi", "text": "अमेज़न वेब सर्विसेज इनवॉइस\nइनवॉइस संख्या: AWS-2026-98721\nदिनांक: 2026-05-12\nबिल प्राप्तकर्ता: नवीन कुमार, बैंगलोर, कर्नाटक\nकुल देय राशि: $142.50\nभुगतान विधि: क्रेडिट कार्ड अंत में 4321"}
                ]
            },
            {
                "filename": "naveen_resume_fullstack.png",
                "file_type": "image/png",
                "file_size": 182000,
                "text": "NAVEEN KUMAR - FULL STACK DEVELOPER\nEmail: naveen@example.com | Phone: +91 98765 43210\nEducation: B.E. Computer Science, Bangalore University\nSkills: Python, FastAPI, React, Node.js, PostgreSQL, Docker\nExperience: Software Engineer Intern at TechCorp (2025-Present)\n- Built REST APIs using FastAPI\n- Designed responsive UI using Tailwind CSS and React.",
                "lang": "en",
                "conf": "97.8%",
                "class": "Resume",
                "entities": {
                    "emails": ["naveen@example.com"],
                    "phones": ["+91 98765 43210"],
                    "dates": ["2025-06-01"],
                    "names": ["Naveen Kumar"],
                    "addresses": ["Bangalore University"],
                    "currency": []
                },
                "trans": []
            },
            {
                "filename": "hindi_birth_certificate.jpg",
                "file_type": "image/jpeg",
                "file_size": 310000,
                "text": "उत्तर प्रदेश सरकार\nजन्म प्रमाण पत्र (Birth Certificate)\nप्रमाणित किया जाता है कि राहुल शर्मा का जन्म दिनांक 10/12/2001 को लखनऊ में हुआ था।\nपिता का नाम: राकेश शर्मा\nमाता का नाम: सुनीता शर्मा\nपंजीकरण संख्या: UP-Birth-2001-9988",
                "lang": "hi",
                "conf": "94.5%",
                "class": "Certificate",
                "entities": {
                    "emails": [],
                    "phones": [],
                    "dates": ["10/12/2001"],
                    "names": ["राहुल शर्मा", "राकेश शर्मा", "सुनीता शर्मा"],
                    "addresses": ["लखनऊ"],
                    "currency": []
                },
                "trans": [
                    {"lang": "en", "text": "Government of Uttar Pradesh\nBirth Certificate\nIt is certified that Rahul Sharma was born on date 10/12/2001 in Lucknow.\nFather's Name: Rakesh Sharma\nMother's Name: Sunita Sharma\nRegistration Number: UP-Birth-2001-9988"}
                ]
            },
            {
                "filename": "tamil_receipt_supermarket.png",
                "file_type": "image/png",
                "file_size": 95000,
                "text": "சரவணா சூப்பர் மார்க்கெட்\nசென்னை, தமிழ்நாடு\nதேதி: 05-06-2026\nபொருட்கள்:\n1. அரிசி 5 கிலோ - ₹350.00\n2. சமையல் எண்ணெய் - ₹180.00\n3. சர்க்கரை 2 கிலோ - ₹90.00\nமொத்த தொகை: ₹620.00\nநன்றி! மீண்டும் வருக!",
                "lang": "ta",
                "conf": "95.1%",
                "class": "Receipt",
                "entities": {
                    "emails": [],
                    "phones": [],
                    "dates": ["05-06-2026"],
                    "names": [],
                    "addresses": ["சென்னை, தமிழ்நாடு"],
                    "currency": ["₹350.00", "₹180.00", "₹90.00", "₹620.00"]
                },
                "trans": [
                    {"lang": "en", "text": "Saravana Supermarket\nChennai, Tamil Nadu\nDate: 05-06-2026\nItems:\n1. Rice 5kg - ₹350.00\n2. Cooking Oil - ₹180.00\n3. Sugar 2kg - ₹90.00\nTotal Amount: ₹620.00\nThank you! Visit Again!"}
                ]
            },
            {
                "filename": "college_exam_telugu.pdf",
                "file_type": "application/pdf",
                "file_size": 412000,
                "text": "శ్రీ వేంకటేశ్వర విశ్వవిద్యాలయం\nబి.ఎస్.సి మొదటి సంవత్సరం పరీక్ష - మే 2026\nకంప్యూటర్ సైన్స్ - పేపర్ I\nసమయం: 3 గంటలు | గరిష్ట మార్కులు: 70\nవిభాగము ఎ: క్రింది ప్రశ్నలకు సమాధానాలు రాయండి.",
                "lang": "te",
                "conf": "92.8%",
                "class": "Question Paper",
                "entities": {
                    "emails": [],
                    "phones": [],
                    "dates": ["மே 2026"],
                    "names": [],
                    "addresses": [],
                    "currency": []
                },
                "trans": []
            },
            {
                "filename": "aadhaar_card_mock.jpg",
                "file_type": "image/jpeg",
                "file_size": 150000,
                "text": "भारत विशिष्ट पहचान प्राधिकरण (UIDAI)\nGovernment of India\nनवीन कुमार (Naveen Kumar)\nजन्म तिथि / DOB: 15/08/2000\nपुरुष / Male\nआधार संख्या / Aadhaar No: 1234 5678 9012\nमेरा आधार, मेरी पहचान",
                "lang": "hi",
                "conf": "96.4%",
                "class": "ID Card",
                "entities": {
                    "emails": [],
                    "phones": [],
                    "dates": ["15/08/2000"],
                    "names": ["Naveen Kumar", "नवीन कुमार"],
                    "addresses": [],
                    "currency": []
                },
                "trans": [
                    {"lang": "en", "text": "Unique Identification Authority of India (UIDAI)\nGovernment of India\nNaveen Kumar\nDOB: 15/08/2000\nMale\nAadhaar No: 1234 5678 9012\nMy Aadhaar, My Identity"}
                ]
            }
        ]
        
        # Ensure uploads folder has mock physical files so downloads do not throw errors
        os.makedirs("uploads", exist_ok=True)
        
        for idx, doc_data in enumerate(mock_docs_data):
            # 1. Create a dummy file on disk
            mock_filename = f"{user.id}_mock_{idx}_{doc_data['filename']}"
            mock_path = os.path.join("uploads", mock_filename)
            with open(mock_path, "w", encoding="utf-8") as f:
                f.write(doc_data["text"])
            
            # 2. Save Document entry
            doc_obj = Document(
                filename=doc_data["filename"],
                file_path=mock_path,
                file_type=doc_data["file_type"],
                file_size=doc_data["file_size"],
                owner_id=user.id,
                upload_date=datetime.now() - timedelta(days=idx)
            )
            db.add(doc_obj)
            db.commit()
            db.refresh(doc_obj)
            
            # 3. Save OCR Result
            ocr_obj = OCRResult(
                document_id=doc_obj.id,
                extracted_text=doc_data["text"],
                language=doc_data["lang"],
                confidence_score=doc_data["conf"],
                classification=doc_data["class"],
                metadata_json=json.dumps(doc_data["entities"])
            )
            db.add(ocr_obj)
            db.commit()
            
            # 4. Save Translations
            for t_data in doc_data["trans"]:
                t_obj = Translation(
                    document_id=doc_obj.id,
                    target_language=t_data["lang"],
                    translated_text=t_data["text"]
                )
                db.add(t_obj)
            db.commit()
            
        print("Creating mock search queries...")
        mock_queries = ["invoice", "Naveen", "Rahul Sharma", "receipt", "Aadhaar"]
        for idx, q in enumerate(mock_queries):
            log_obj = SearchLog(
                user_id=user.id,
                query=q,
                search_date=datetime.now() - timedelta(hours=idx * 2)
            )
            db.add(log_obj)
        db.commit()
        
        print("Database seeding completed successfully!")
        print("---------------------------------------")
        print("Admin Credentials:")
        print("  Email:    admin@docreader.com")
        print("  Password: adminpassword")
        print("Regular User Credentials:")
        print("  Email:    user@docreader.com")
        print("  Password: userpassword")
        print("---------------------------------------")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
