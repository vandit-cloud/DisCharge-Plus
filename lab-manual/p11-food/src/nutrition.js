import { foods } from "./foods.js";

const ACTIVITY = { sedentary: 1.2, light: 1.375, moderate: 1.55, active: 1.725 };
const GOAL_CHANGE = { lose: -500, maintain: 0, gain: 300 }; // kcal per day
const MEAL_SHARE = { breakfast: 0.25, lunch: 0.35, snack: 0.1, dinner: 0.3 };

// Daily needs from the Mifflin-St Jeor equation
export function dailyNeeds({ age, gender, weight, height, activity, goal }) {
  const bmr = 10 * weight + 6.25 * height - 5 * age + (gender === "male" ? 5 : -161);
  const calories = Math.round(bmr * ACTIVITY[activity] + GOAL_CHANGE[goal]);
  const protein = Math.round(weight * (goal === "gain" ? 1.6 : 1.0)); // grams per day
  const bmi = weight / (height / 100) ** 2;
  return { bmr: Math.round(bmr), calories, protein, bmi: bmi.toFixed(1) };
}

// Number of servings (in steps of 0.5, between 1 and 2) that comes closest to the meal's calorie target
function servingsFor(food, target) {
  return Math.min(2, Math.max(1, Math.round((target / food.cal) * 2) / 2));
}

// Pick the best food for each meal.
// Score = protein per 100 kcal, so foods that keep you full and build muscle come first.
// The portion size is then scaled so the meal meets its share of the daily calories.
export function recommend(profile, needs) {
  const allowed = foods
    .filter((f) => profile.diet === "nonveg" || f.veg)
    .filter((f) => !profile.diabetic || f.lowGI);

  return Object.entries(MEAL_SHARE).map(([meal, share]) => {
    const target = needs.calories * share;
    const options = allowed
      .filter((f) => f.meal === meal)
      .map((f) => {
        const servings = servingsFor(f, target);
        return {
          ...f,
          servings,
          cal: Math.round(f.cal * servings),
          protein: Math.round(f.protein * servings),
          carbs: Math.round(f.carbs * servings),
          fat: Math.round(f.fat * servings),
          score: (f.protein / f.cal) * 100,
        };
      })
      .sort((a, b) => b.score - a.score);
    return { meal, target: Math.round(target), best: options[0], alternatives: options.slice(1, 3) };
  });
}
