"""
Booking System with Payment Integration
"""
from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional
from datetime import datetime, date
import uuid
from pydantic import BaseModel

from models import Booking, BookingStatus, User
from auth_routes import get_current_user
from tour_routes import packages_db, initialize_sample_data

router = APIRouter()

# In-memory booking storage (replace with database in production)
bookings_db: List[Booking] = []

class BookingRequest(BaseModel):
    package_id: str
    travel_date: date
    number_of_travelers: int
    special_requests: Optional[str] = None
    contact_info: dict

class PaymentRequest(BaseModel):
    booking_id: str
    payment_method: str  # credit_card, paypal, bank_transfer
    payment_details: dict  # Mock payment details

class BookingResponse(BaseModel):
    booking: Booking
    payment_url: Optional[str] = None
    confirmation_code: str

def calculate_total_amount(package_id: str, number_of_travelers: int) -> float:
    """Calculate total booking amount"""
    initialize_sample_data()
    
    package = next((p for p in packages_db if p.id == package_id), None)
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    base_amount = package.price * number_of_travelers
    
    # Apply discounts for group bookings
    if number_of_travelers >= 5:
        base_amount *= 0.9  # 10% discount for 5+ people
    elif number_of_travelers >= 10:
        base_amount *= 0.85  # 15% discount for 10+ people
    
    # Add taxes (10%)
    total_amount = base_amount * 1.1
    
    return round(total_amount, 2)

def generate_confirmation_code() -> str:
    """Generate unique confirmation code"""
    return f"TC{uuid.uuid4().hex[:8].upper()}"

def validate_booking_request(request: BookingRequest) -> dict:
    """Validate booking request and return validation results"""
    initialize_sample_data()
    
    errors = []
    
    # Check if package exists
    package = next((p for p in packages_db if p.id == request.package_id), None)
    if not package:
        errors.append("Package not found")
        return {"valid": False, "errors": errors, "package": None}
    
    # Check group size constraints
    if request.number_of_travelers < package.min_group_size:
        errors.append(f"Minimum group size is {package.min_group_size}")
    
    if request.number_of_travelers > package.max_group_size:
        errors.append(f"Maximum group size is {package.max_group_size}")
    
    # Check travel date (must be in future)
    if request.travel_date <= date.today():
        errors.append("Travel date must be in the future")
    
    # Check required contact info
    required_contacts = ["full_name", "email", "phone"]
    for field in required_contacts:
        if field not in request.contact_info or not request.contact_info[field]:
            errors.append(f"Contact info missing: {field}")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "package": package
    }

# API Endpoints

@router.post("/bookings", response_model=BookingResponse)
async def create_booking(
    booking_request: BookingRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a new booking"""
    # Validate booking request
    validation = validate_booking_request(booking_request)
    if not validation["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"errors": validation["errors"]}
        )
    
    # Calculate total amount
    total_amount = calculate_total_amount(
        booking_request.package_id,
        booking_request.number_of_travelers
    )
    
    # Create booking
    booking_id = str(uuid.uuid4())
    confirmation_code = generate_confirmation_code()
    
    new_booking = Booking(
        id=booking_id,
        user_id=current_user.id,
        package_id=booking_request.package_id,
        booking_date=datetime.now(),
        travel_date=booking_request.travel_date,
        number_of_travelers=booking_request.number_of_travelers,
        total_amount=total_amount,
        status=BookingStatus.PENDING,
        special_requests=booking_request.special_requests,
        contact_info=booking_request.contact_info,
        payment_status="pending"
    )
    
    # Add to database
    bookings_db.append(new_booking)
    
    # Add to user's booking history
    current_user.booking_history.append(booking_id)
    
    # Generate mock payment URL
    payment_url = f"https://payment-gateway.com/pay/{booking_id}"
    
    return BookingResponse(
        booking=new_booking,
        payment_url=payment_url,
        confirmation_code=confirmation_code
    )

@router.get("/bookings", response_model=List[Booking])
async def get_user_bookings(current_user: User = Depends(get_current_user)):
    """Get all bookings for current user"""
    user_bookings = [
        booking for booking in bookings_db 
        if booking.user_id == current_user.id
    ]
    return user_bookings

@router.get("/bookings/{booking_id}", response_model=Booking)
async def get_booking(
    booking_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get specific booking details"""
    booking = next((b for b in bookings_db if b.id == booking_id), None)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return booking

@router.post("/bookings/{booking_id}/payment")
async def process_payment(
    booking_id: str,
    payment_request: PaymentRequest,
    current_user: User = Depends(get_current_user)
):
    """Process payment for booking"""
    booking = next((b for b in bookings_db if b.id == booking_id), None)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Check if booking is still pending
    if booking.status != BookingStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking is not in pending state"
        )
    
    # Mock payment processing
    if payment_request.payment_method in ["credit_card", "paypal", "bank_transfer"]:
        # Simulate payment success (in real implementation, integrate with payment gateway)
        booking.payment_status = "completed"
        booking.status = BookingStatus.CONFIRMED
        
        return {
            "message": "Payment processed successfully",
            "booking_status": "confirmed",
            "confirmation_code": generate_confirmation_code(),
            "payment_id": f"PAY_{uuid.uuid4().hex[:8].upper()}"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment method"
        )

@router.put("/bookings/{booking_id}/cancel")
async def cancel_booking(
    booking_id: str,
    cancellation_reason: str,
    current_user: User = Depends(get_current_user)
):
    """Cancel a booking"""
    booking = next((b for b in bookings_db if b.id == booking_id), None)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Check if booking can be cancelled
    if booking.status == BookingStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel completed booking"
        )
    
    # Calculate cancellation policy
    days_until_travel = (booking.travel_date - date.today()).days
    refund_percentage = 0.0
    
    if days_until_travel >= 30:
        refund_percentage = 1.0  # Full refund
    elif days_until_travel >= 14:
        refund_percentage = 0.75  # 75% refund
    elif days_until_travel >= 7:
        refund_percentage = 0.5   # 50% refund
    elif days_until_travel >= 3:
        refund_percentage = 0.25  # 25% refund
    # Less than 3 days: no refund
    
    # Update booking
    booking.status = BookingStatus.CANCELLED
    booking.cancellation_reason = cancellation_reason
    
    refund_amount = booking.total_amount * refund_percentage
    
    return {
        "message": "Booking cancelled successfully",
        "refund_amount": refund_amount,
        "refund_percentage": refund_percentage * 100,
        "processing_time": "5-7 business days"
    }

@router.put("/bookings/{booking_id}/modify")
async def modify_booking(
    booking_id: str,
    modifications: dict,
    current_user: User = Depends(get_current_user)
):
    """Modify existing booking"""
    booking = next((b for b in bookings_db if b.id == booking_id), None)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Check if booking can be modified
    if booking.status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking cannot be modified in current state"
        )
    
    modification_fee = 50.0  # Base modification fee
    
    # Apply modifications
    if "travel_date" in modifications:
        new_date = datetime.strptime(modifications["travel_date"], "%Y-%m-%d").date()
        if new_date <= date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New travel date must be in the future"
            )
        booking.travel_date = new_date
    
    if "number_of_travelers" in modifications:
        new_count = int(modifications["number_of_travelers"])
        initialize_sample_data()
        package = next((p for p in packages_db if p.id == booking.package_id), None)
        
        if package and (new_count < package.min_group_size or new_count > package.max_group_size):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Group size must be between {package.min_group_size} and {package.max_group_size}"
            )
        
        # Recalculate total amount
        old_amount = booking.total_amount
        booking.number_of_travelers = new_count
        booking.total_amount = calculate_total_amount(booking.package_id, new_count)
        
        # Additional payment required if new amount is higher
        amount_difference = booking.total_amount - old_amount
    
    if "special_requests" in modifications:
        booking.special_requests = modifications["special_requests"]
    
    return {
        "message": "Booking modified successfully",
        "modification_fee": modification_fee,
        "new_total_amount": booking.total_amount,
        "additional_payment_required": max(0, amount_difference) if 'amount_difference' in locals() else 0
    }

@router.get("/bookings/{booking_id}/invoice")
async def get_booking_invoice(
    booking_id: str,
    current_user: User = Depends(get_current_user)
):
    """Generate invoice for booking"""
    booking = next((b for b in bookings_db if b.id == booking_id), None)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Check if user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    initialize_sample_data()
    package = next((p for p in packages_db if p.id == booking.package_id), None)
    
    invoice = {
        "invoice_number": f"INV-{booking.id[:8].upper()}",
        "booking_id": booking.id,
        "invoice_date": datetime.now().isoformat(),
        "customer": {
            "name": booking.contact_info.get("full_name"),
            "email": booking.contact_info.get("email"),
            "phone": booking.contact_info.get("phone")
        },
        "package": {
            "title": package.title if package else "Unknown Package",
            "destination": f"{package.destination['city']}, {package.destination['country']}" if package else "Unknown",
            "duration": f"{package.duration} days" if package else "",
            "travel_date": booking.travel_date.isoformat()
        },
        "breakdown": {
            "base_price": package.price if package else 0,
            "number_of_travelers": booking.number_of_travelers,
            "subtotal": booking.total_amount / 1.1,  # Remove tax
            "tax_rate": "10%",
            "tax_amount": booking.total_amount - (booking.total_amount / 1.1),
            "total_amount": booking.total_amount
        },
        "payment_status": booking.payment_status,
        "booking_status": booking.status.value
    }
    
    return invoice

# Demo booking for testing
@router.post("/demo/create-sample-booking")
async def create_sample_booking():
    """Create a sample booking for testing"""
    sample_booking = Booking(
        id="booking_001",
        user_id="demo_user_001",
        package_id="pkg_001",
        booking_date=datetime.now(),
        travel_date=date.today().replace(month=date.today().month + 2),
        number_of_travelers=2,
        total_amount=5499.98,
        status=BookingStatus.CONFIRMED,
        contact_info={
            "full_name": "Demo User",
            "email": "demo@tourprovider.com",
            "phone": "+1-555-0123"
        },
        payment_status="completed"
    )
    
    # Add to database if not exists
    existing_booking = next((b for b in bookings_db if b.id == sample_booking.id), None)
    if not existing_booking:
        bookings_db.append(sample_booking)
    
    return {"message": "Sample booking created", "booking_id": sample_booking.id}