# End-to-End Test Conversation

## Test details

- Interface: command-line application
- Model: `gpt-4.1-mini`
- Booking: `LH123456` from the supplied mock API
- Result: Passed

## Transcript

> **Assistant:** Hello. I can help you add luggage to an existing booking.  
> **Customer:** I'd like to add luggage to my booking.  
> **Assistant:** Could you please provide your booking reference?  
> **Customer:** LH123456  
> **Assistant:** You can add the following luggage options: 20kg checked bag for £38, 26kg checked bag for £55, cabin overhead bag (up to 10kg) for £24, or sports equipment case for £68. Which passenger would you like to add luggage for?  
> **Customer:** The first passenger.  
> **Assistant:** Which luggage option would you like to add for Emma Rivers: 20kg checked bag, 26kg checked bag, cabin overhead bag, or sports equipment case?  
> **Customer:** One 26kg checked bag on both flights.  
> **Assistant:** To confirm, you want to add one 26kg checked bag for Emma Rivers on both outbound and return flights for £55. Shall I proceed?  
> **Customer:** Yes, please.  
> **Assistant:** The 26kg checked bag for Emma Rivers on both flights has been added successfully for £55. Your confirmation code is `LUG-2B367FAA04`. Is there anything else I can help with?

## Checks performed

- The assistant requested the missing booking reference.
- The booking was looked up before luggage options were presented.
- Only prices and options returned by the mock API were shown.
- The assistant collected passenger and luggage details.
- A complete summary was shown before the addition.
- The assistant waited for an explicit confirmation.
- Success, price, and the confirmation code were reported only after the addition API succeeded.