# Booking Service Upgrade TODO

## Model Enhancements
- [ ] Add vehicle details fields to Booking model (make, model, year, plate, VIN, color, mileage, fuel_type)
- [ ] Add customer contact fields (phone, email, address)
- [ ] Add priority level field (low, normal, high, emergency)
- [ ] Add status tracking fields (status_changed_at, status_notes)
- [ ] Add specific services field (JSONField for detailed services)
- [ ] Add location fields (pickup_location, dropoff_location)
- [ ] Add payment info fields (payment_method, payment_status)
- [ ] Add attachments field (JSONField for photos/documents)
- [ ] Add follow-up fields (follow_up_required, follow_up_date, follow_up_notes)
- [ ] Add feedback fields (customer_rating, customer_feedback)

## Template Updates
- [ ] Update my_bookings.html to display expanded booking details
- [ ] Update shop_detail.html booking form to collect new information
- [ ] Add sections for vehicle details, priority, location, etc.

## Migration
- [ ] Create Django migration for new Booking model fields

## Testing
- [ ] Test booking creation with new fields
- [ ] Test template display of expanded information
