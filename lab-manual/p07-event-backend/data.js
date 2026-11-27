// Event presets for the three projects asked for in the practical.
export const eventTypes = {
  meeting: {
    label: "Company Meeting",
    defaultGuests: 30,
    needs: ["projector", "wifi"],
    checklist: ["Send calendar invite", "Book projector", "Arrange tea and snacks", "Print agenda"],
  },
  birthday: {
    label: "Birthday Celebration",
    defaultGuests: 50,
    needs: ["decoration", "catering"],
    checklist: ["Order cake", "Balloon decoration", "Music playlist", "Return gifts"],
  },
  concert: {
    label: "Music Concert",
    defaultGuests: 1000,
    needs: ["stage", "sound", "parking"],
    checklist: ["Police permission", "Sound check", "Ticketing", "Security staff", "First-aid desk"],
  },
};

// Venues with their GPS location (latitude, longitude)
export const venues = [
  { id: 1, name: "Hotel Lotus Board Room", city: "Ahmedabad", lat: 23.0300, lng: 72.5070, capacity: 40, price: 12000, facilities: ["projector", "wifi", "catering"] },
  { id: 2, name: "Tech Park Conference Hall", city: "Ahmedabad", lat: 23.1010, lng: 72.5400, capacity: 200, price: 45000, facilities: ["projector", "wifi", "parking"] },
  { id: 3, name: "Party Hut Cafe", city: "Ahmedabad", lat: 23.0120, lng: 72.5250, capacity: 60, price: 9000, facilities: ["decoration", "catering", "wifi"] },
  { id: 4, name: "Garden Lawns", city: "Ahmedabad", lat: 23.0500, lng: 72.4900, capacity: 700, price: 90000, facilities: ["decoration", "catering", "parking", "stage"] },
  { id: 5, name: "Riverfront Open Arena", city: "Ahmedabad", lat: 23.0350, lng: 72.5780, capacity: 5000, price: 250000, facilities: ["stage", "sound", "parking"] },
  { id: 6, name: "Mahatma Mandir", city: "Gandhinagar", lat: 23.2160, lng: 72.6400, capacity: 4000, price: 300000, facilities: ["stage", "sound", "parking", "projector", "wifi"] },
  { id: 7, name: "Infocity Club Room", city: "Gandhinagar", lat: 23.1900, lng: 72.6300, capacity: 35, price: 8000, facilities: ["projector", "wifi"] },
  { id: 8, name: "Akota Party Plot", city: "Vadodara", lat: 22.2950, lng: 73.1700, capacity: 800, price: 70000, facilities: ["decoration", "catering", "parking", "stage", "sound"] },
];
