
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from pathlib import Path
from datetime import datetime
import json, csv, io

app = Flask(__name__)
app.secret_key = "local-places-demo-key"
DATA_FILE = Path(__file__).with_name("places.json")

SEED_DATA = [
    {"id": 1, "name": "City Central Library", "category": "Education", "address": "Abids, Hyderabad", "distance_km": 2.4, "rating": 4.6, "status": "Open", "notes": "Quiet study spaces and books"},
    {"id": 2, "name": "NTR Gardens", "category": "Park", "address": "Necklace Road, Hyderabad", "distance_km": 5.1, "rating": 4.3, "status": "Open", "notes": "Public garden and recreation"},
    {"id": 3, "name": "Apollo Pharmacy", "category": "Healthcare", "address": "Himayatnagar, Hyderabad", "distance_km": 3.2, "rating": 4.1, "status": "Open", "notes": "Pharmacy and health essentials"},
    {"id": 4, "name": "Metro Rail Station", "category": "Transport", "address": "Ameerpet, Hyderabad", "distance_km": 4.0, "rating": 4.4, "status": "Open", "notes": "Metro connectivity"},
    {"id": 5, "name": "Osmania University", "category": "Education", "address": "Amberpet, Hyderabad", "distance_km": 7.8, "rating": 4.5, "status": "Open", "notes": "University campus"},
    {"id": 6, "name": "Community Sports Ground", "category": "Sports", "address": "Tarnaka, Hyderabad", "distance_km": 6.3, "rating": 4.0, "status": "Maintenance", "notes": "Outdoor sports facility"}
]

def load_places():
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else SEED_DATA.copy()
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        save_places(SEED_DATA)
        return SEED_DATA.copy()

def save_places(places):
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(places, f, indent=2, ensure_ascii=False)

def valid_place(form):
    name = form.get("name", "").strip()
    category = form.get("category", "").strip()
    address = form.get("address", "").strip()
    status = form.get("status", "Open").strip()
    try:
        distance = float(form.get("distance_km", ""))
        rating = float(form.get("rating", ""))
    except (TypeError, ValueError):
        return None, "Distance and rating must be numbers."
    if not name or not category or not address:
        return None, "Name, category, and address are required."
    if len(name) > 70 or len(address) > 120:
        return None, "Name or address is too long."
    if not 0 <= distance <= 500:
        return None, "Distance must be between 0 and 500 km."
    if not 0 <= rating <= 5:
        return None, "Rating must be between 0 and 5."
    if status not in ("Open", "Closed", "Maintenance"):
        return None, "Choose a valid status."
    return {"name": name, "category": category, "address": address,
            "distance_km": round(distance, 2), "rating": round(rating, 1),
            "status": status, "notes": form.get("notes", "").strip()}, None

@app.route("/")
def index():
    places = load_places()
    q = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()
    filtered = [p for p in places
                if (not q or q in p["name"].lower() or q in p["address"].lower() or q in p.get("notes", "").lower())
                and (not category or p["category"] == category)
                and (not status or p["status"] == status)]
    categories = sorted({p["category"] for p in places})
    return render_template("index.html", places=filtered, all_count=len(places),
                           categories=categories, q=request.args.get("q", ""),
                           selected_category=category, selected_status=status)

@app.route("/add", methods=["POST"])
def add():
    place, error = valid_place(request.form)
    if error:
        flash(error, "error")
        return redirect(url_for("index"))
    places = load_places()
    place["id"] = max([p.get("id", 0) for p in places] + [0]) + 1
    places.append(place)
    save_places(places)
    flash("Place added and saved successfully.", "success")
    return redirect(url_for("index"))

@app.route("/delete/<int:place_id>", methods=["POST"])
def delete(place_id):
    places = load_places()
    updated = [p for p in places if p.get("id") != place_id]
    if len(updated) == len(places):
        flash("Place not found.", "error")
    else:
        save_places(updated)
        flash("Place deleted.", "success")
    return redirect(url_for("index"))

@app.route("/summary")
def summary():
    places = load_places()
    total = len(places)
    average_distance = round(sum(p["distance_km"] for p in places) / total, 2) if total else 0
    average_rating = round(sum(p["rating"] for p in places) / total, 2) if total else 0
    statuses = {s: sum(1 for p in places if p["status"] == s) for s in ("Open", "Closed", "Maintenance")}
    categories = {}
    for p in places:
        categories[p["category"]] = categories.get(p["category"], 0) + 1
    return render_template("summary.html", total=total, average_distance=average_distance,
                           average_rating=average_rating, statuses=statuses, categories=categories)

@app.route("/export/csv")
def export_csv():
    places = load_places()
    output = io.StringIO()
    fields = ["id", "name", "category", "address", "distance_km", "rating", "status", "notes"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(places)
    mem = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="local_places_report.csv")

@app.route("/export/json")
def export_json():
    mem = io.BytesIO(json.dumps(load_places(), indent=2, ensure_ascii=False).encode("utf-8"))
    mem.seek(0)
    return send_file(mem, mimetype="application/json", as_attachment=True, download_name="local_places_report.json")

if __name__ == "__main__":
    load_places()
    app.run(debug=True)
