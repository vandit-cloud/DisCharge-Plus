// Venue list. "suits" says which kinds of event each venue is good for.
export const venues = [
  { id: 1, name: "Party Hut Cafe", capacity: 40, pricePerDay: 8000, suits: ["birthday"], area: "Satellite" },
  { id: 2, name: "Board Room, Hotel Lotus", capacity: 25, pricePerDay: 12000, suits: ["meeting"], area: "SG Highway" },
  { id: 3, name: "Sunrise Banquet Hall", capacity: 250, pricePerDay: 60000, suits: ["birthday", "wedding", "conference"], area: "Bodakdev" },
  { id: 4, name: "Tech Park Conference Centre", capacity: 150, pricePerDay: 45000, suits: ["meeting", "conference"], area: "Gota" },
  { id: 5, name: "Riverfront Open Arena", capacity: 3000, pricePerDay: 250000, suits: ["concert"], area: "Riverfront" },
  { id: 6, name: "Garden Lawns", capacity: 600, pricePerDay: 90000, suits: ["wedding", "birthday", "concert"], area: "Thaltej" },
  { id: 7, name: "City Auditorium", capacity: 900, pricePerDay: 120000, suits: ["concert", "conference"], area: "Navrangpura" },
  { id: 8, name: "Rooftop Lounge", capacity: 80, pricePerDay: 20000, suits: ["birthday", "meeting"], area: "Prahlad Nagar" },
];

export const eventTypes = {
  meeting: "Company Meeting",
  birthday: "Birthday Party",
  wedding: "Wedding",
  conference: "Conference",
  concert: "Music Concert",
};

// Suggest venues that suit the event type and can hold the crowd.
// A venue more than 3x too big feels empty, so it is left out.
// Best fit first: the smaller the empty space, the better.
export function suggestVenues(type, guests, budget) {
  return venues
    .filter((v) => v.suits.includes(type))
    .filter((v) => v.capacity >= guests && v.capacity <= guests * 3)
    .filter((v) => !budget || v.pricePerDay <= budget)
    .map((v) => ({ ...v, fit: Math.round((guests / v.capacity) * 100) }))
    .sort((a, b) => b.fit - a.fit);
}
