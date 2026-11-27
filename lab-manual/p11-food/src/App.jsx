import { useState } from "react";
import { dailyNeeds, recommend } from "./nutrition.js";

const START = { age: 21, gender: "male", weight: 70, height: 172, activity: "moderate", goal: "maintain", diet: "veg", diabetic: false };

function App() {
  const [profile, setProfile] = useState(START);
  const [plan, setPlan] = useState(null);

  function handleChange(e) {
    const { name, value, type, checked } = e.target;
    setProfile({ ...profile, [name]: type === "checkbox" ? checked : type === "number" ? Number(value) : value });
  }

  function generate(e) {
    e.preventDefault();
    const needs = dailyNeeds(profile);
    setPlan({ needs, meals: recommend(profile, needs) });
  }

  const totals = plan && plan.meals.reduce(
    (sum, m) => ({ cal: sum.cal + (m.best?.cal || 0), protein: sum.protein + (m.best?.protein || 0) }),
    { cal: 0, protein: 0 }
  );

  return (
    <div className="app">
      <h1>NutriPlate</h1>
      <p className="sub">Food recommendations based on your nutrition needs</p>

      <form className="profile" onSubmit={generate}>
        <label>Age <input name="age" type="number" value={profile.age} onChange={handleChange} /></label>
        <label>Gender
          <select name="gender" value={profile.gender} onChange={handleChange}>
            <option value="male">Male</option><option value="female">Female</option>
          </select>
        </label>
        <label>Weight (kg) <input name="weight" type="number" value={profile.weight} onChange={handleChange} /></label>
        <label>Height (cm) <input name="height" type="number" value={profile.height} onChange={handleChange} /></label>
        <label>Activity
          <select name="activity" value={profile.activity} onChange={handleChange}>
            <option value="sedentary">Sedentary</option><option value="light">Light</option>
            <option value="moderate">Moderate</option><option value="active">Very active</option>
          </select>
        </label>
        <label>Goal
          <select name="goal" value={profile.goal} onChange={handleChange}>
            <option value="lose">Lose weight</option><option value="maintain">Maintain</option>
            <option value="gain">Gain muscle</option>
          </select>
        </label>
        <label>Diet
          <select name="diet" value={profile.diet} onChange={handleChange}>
            <option value="veg">Vegetarian</option><option value="nonveg">Non-vegetarian</option>
          </select>
        </label>
        <label className="check">
          <input name="diabetic" type="checkbox" checked={profile.diabetic} onChange={handleChange} /> Diabetic (low GI only)
        </label>
        <button type="submit">Recommend Food</button>
      </form>

      {plan && (
        <>
          <div className="stats">
            <div><b>{plan.needs.bmi}</b><span>BMI</span></div>
            <div><b>{plan.needs.bmr}</b><span>BMR (kcal)</span></div>
            <div><b>{plan.needs.calories}</b><span>Daily calories</span></div>
            <div><b>{plan.needs.protein} g</b><span>Daily protein</span></div>
          </div>

          <div className="meals">
            {plan.meals.map((m) => (
              <div key={m.meal} className="meal">
                <h3>{m.meal} <small>target {m.target} kcal</small></h3>
                {m.best ? (
                  <>
                    <p className="best">{m.best.name} {m.best.servings > 1 && <span>x {m.best.servings}</span>}</p>
                    <p className="macros">{m.best.cal} kcal · P {m.best.protein} g · C {m.best.carbs} g · F {m.best.fat} g</p>
                    {m.alternatives.length > 0 && <p className="alt">Or: {m.alternatives.map((a) => a.name).join(", ")}</p>}
                  </>
                ) : (
                  <p className="alt">No matching food</p>
                )}
              </div>
            ))}
          </div>

          <p className="total">
            Plan total: <b>{totals.cal} kcal</b> of {plan.needs.calories} &nbsp;|&nbsp; Protein <b>{totals.protein} g</b> of {plan.needs.protein} g
          </p>
        </>
      )}
    </div>
  );
}

export default App;
