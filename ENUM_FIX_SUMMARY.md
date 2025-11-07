# Enum Value Mismatch Fix

## 🐛 Problem

The application was experiencing `KeyError` and `500 Internal Server Error` when trying to login or access user data.

**Root Cause**: Python enum values were **lowercase** while PostgreSQL enum values were **UPPERCASE**

## 🔍 What Happened

When SQLAlchemy creates PostgreSQL enums, it uses the Python enum's **name** (which is uppercase), not the **value**. This resulted in:

- Python: `STUDENT = "student"` → Database: `'STUDENT'` 
- When reading from DB: SQLAlchemy looks for Python enum with value `"STUDENT"` → ❌ Not found

## ✅ Solution

Updated all Python enum values to match the database (UPPERCASE):

### Before
```python
class UserRole(str, PyEnum):
    STUDENT = "student"  # ❌ Wrong
```

### After
```python
class UserRole(str, PyEnum):
    STUDENT = "STUDENT"  # ✅ Correct
```

## 📋 Files Updated

1. **app/domain/users/models.py**
   - `UserRole`: STUDENT, LANDLORD, ORGANISER, SECURITY_COMPANY, ADMIN
   - `UserStatus`: ACTIVE, INACTIVE, SUSPENDED, PENDING_VERIFICATION
   - `OAuthProvider`: GOOGLE, FACEBOOK, GITHUB, KEYCLOAK

2. **app/domain/properties/models.py**
   - `PropertyType`: APARTMENT, HOUSE, STUDIO, SHARED_ROOM, STUDENT_HALL, HOSTEL
   - `PropertyStatus`: DRAFT, ACTIVE, INACTIVE, RENTED, MAINTENANCE
   - `AvailabilityStatus`: AVAILABLE, RESERVED, BOOKED, BLOCKED
   - `MediaType`: IMAGE, VIDEO, VIRTUAL_TOUR

3. **app/domain/bookings/models.py**
   - `BookingStatus`: PENDING, CONFIRMED, CANCELLED, EXPIRED, COMPLETED
   - `LeaseStatus`: ACTIVE, EXPIRED, TERMINATED, RENEWED

4. **app/domain/payments/models.py**
   - `PaymentMethodType`: CARD, BANK_TRANSFER, MOBILE_MONEY, WALLET
   - `PaymentStatus`: PENDING, PROCESSING, SUCCEEDED, FAILED, CANCELLED, REFUNDED
   - `PaymentType`: BOOKING_DEPOSIT, RENT, TICKET, ORDER, SUBSCRIPTION
   - `SubscriptionStatus`: ACTIVE, CANCELLED, PAST_DUE, EXPIRED

## 🔄 How to Verify All Enum Values

```powershell
# Check all database enums
docker-compose exec postgres psql -U students_hub -d students_hub -c "
SELECT t.typname, string_agg(e.enumlabel, ', ' ORDER BY e.enumsortorder) as values 
FROM pg_type t 
JOIN pg_enum e ON t.oid = e.enumtypid 
GROUP BY t.typname 
ORDER BY t.typname;"
```

## 🎓 Lesson Learned

When using SQLAlchemy's `Enum` type with PostgreSQL:

1. **Option 1**: Use enum names as values (recommended)
   ```python
   class Status(str, PyEnum):
       ACTIVE = "ACTIVE"  # ✅ Name matches value
   ```

2. **Option 2**: Use `native_enum=False` to store as VARCHAR
   ```python
   status = Column(Enum(Status, native_enum=False))
   ```

3. **Option 3**: Explicitly define PostgreSQL enum values
   ```python
   status = Column(
       Enum(Status, 
            values_callable=lambda x: [e.value for e in x],
            create_constraint=True)
   )
   ```

## 🧪 Testing

After the fix, test these scenarios:

1. ✅ User registration with role="STUDENT"
2. ✅ User login
3. ✅ Create property with type="APARTMENT"
4. ✅ Create booking with status="PENDING"
5. ✅ Process payment with status="SUCCEEDED"

## 📚 References

- [SQLAlchemy Enum Type](https://docs.sqlalchemy.org/en/20/core/type_basics.html#sqlalchemy.types.Enum)
- [PostgreSQL Enum Types](https://www.postgresql.org/docs/current/datatype-enum.html)

