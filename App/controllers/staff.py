# App/controllers/staff.py
from App.models import Staff
from App.database import db
from datetime import datetime
from App.controllers.user import get_user_by_id

# Helper function to get the specific Staff object
def get_staff_user(staff_id):
    """Retrieves a Staff user instance by ID and checks for role."""
    user = get_user_by_id(staff_id)
    if not user or user.role != "staff":
        raise PermissionError("Access denied: Only staff members can perform this action.")
    # Cast the generic User to the specific Staff subclass
    return db.session.get(Staff, staff_id)

def get_staff_roster(staff_id):
    """
    Returns the roster (list of shifts) specifically assigned to this staff member.
    Delegates logic to the Staff model's view_roster method.
    """
    try:
        staff = get_staff_user(staff_id) # Raises PermissionError if not staff
        return staff.view_roster()
    except PermissionError as e:
        return {"error": str(e)}, 403


def get_combined_roster(staff_id):
    """Compatibility wrapper expected by other modules (e.g. wsgi).

    Delegates to get_staff_roster which returns the roster JSON or an error tuple.
    """
    return get_staff_roster(staff_id)

def clock_in(staff_id, shift_id):
    """
    Clocks in a staff member for an assigned shift.
    Delegates persistence logic and checks to the Staff model's method.
    """
    try:
        staff = get_staff_user(staff_id)
        # The Staff model handles all clock-in validation and persistence
        return staff.clock_in(shift_id).get_json()
    except PermissionError as e:
        return {"error": str(e)}, 403
    except ValueError as e:
        return {"error": str(e)}, 400

def clock_out(staff_id, shift_id):
    """
    Clocks out a staff member from an assigned shift.
    Delegates persistence logic and checks to the Staff model's method.
    """
    try:
        staff = get_staff_user(staff_id)
        # The Staff model handles all clock-out validation and persistence
        return staff.clock_out(shift_id).get_json()
    except PermissionError as e:
        return {"error": str(e)}, 403
    except ValueError as e:
        return {"error": str(e)}, 400
    
def get_shift(shift_id):
    """Retrieves a single shift object (helper, unchanged)."""
    from App.models import Shift
    shift = db.session.get(Shift, shift_id)
    return shift.get_json() if shift else None