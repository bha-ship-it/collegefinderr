import json
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "college_compass.db")


COLLEGES = [
    {
        "name": "Indian Institute of Technology Bombay",
        "slug": "iit-bombay",
        "city": "Mumbai",
        "state": "Maharashtra",
        "type": "Government",
        "programs": ["Engineering", "Data Science", "Design"],
        "fees": 840000,
        "rating": 4.8,
        "avg_package": 2370000,
        "highest_package": 16800000,
        "image": "https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=900&q=80",
        "overview": "A premier technical institute known for research-led teaching, strong entrepreneurship culture, and exceptional placement outcomes.",
        "highlights": ["NIRF top-tier engineering institute", "Strong startup and research ecosystem", "Excellent national peer group"],
        "courses": [
            {"name": "B.Tech Computer Science", "duration": "4 years", "seats": 120, "fees": 840000},
            {"name": "B.Tech Electrical Engineering", "duration": "4 years", "seats": 135, "fees": 840000},
            {"name": "B.Des", "duration": "4 years", "seats": 45, "fees": 760000},
        ],
        "reviews": [
            {"author": "Ananya", "rating": 4.9, "text": "Academics are intense, but the peer learning and placement support are outstanding."},
            {"author": "Raghav", "rating": 4.7, "text": "The campus has a strong builder culture and professors are accessible during projects."},
        ],
        "cutoffs": {"JEE Main": 120, "JEE Advanced": 2100, "MHT CET": 80},
    },
    {
        "name": "National Institute of Technology Trichy",
        "slug": "nit-trichy",
        "city": "Tiruchirappalli",
        "state": "Tamil Nadu",
        "type": "Government",
        "programs": ["Engineering", "Architecture", "Management"],
        "fees": 625000,
        "rating": 4.6,
        "avg_package": 1450000,
        "highest_package": 5200000,
        "image": "https://images.unsplash.com/photo-1607237138185-eedd9c632b0b?auto=format&fit=crop&w=900&q=80",
        "overview": "A high-performing national institute with broad engineering choices, strong alumni network, and reliable campus recruitment.",
        "highlights": ["Excellent engineering reputation", "Robust student clubs", "Consistent placement outcomes"],
        "courses": [
            {"name": "B.Tech Computer Science", "duration": "4 years", "seats": 110, "fees": 625000},
            {"name": "B.Tech Mechanical Engineering", "duration": "4 years", "seats": 130, "fees": 625000},
            {"name": "B.Arch", "duration": "5 years", "seats": 55, "fees": 780000},
        ],
        "reviews": [
            {"author": "Meera", "rating": 4.6, "text": "Balanced academics and campus life. Placements are dependable across core and tech roles."},
            {"author": "Siddharth", "rating": 4.4, "text": "The alumni network really helps during internships and final placements."},
        ],
        "cutoffs": {"JEE Main": 10500, "JEE Advanced": 26000, "TNEA": 1400},
    },
    {
        "name": "Vellore Institute of Technology",
        "slug": "vit-vellore",
        "city": "Vellore",
        "state": "Tamil Nadu",
        "type": "Private",
        "programs": ["Engineering", "Data Science", "Biotechnology"],
        "fees": 780000,
        "rating": 4.3,
        "avg_package": 920000,
        "highest_package": 8800000,
        "image": "https://images.unsplash.com/photo-1577896851231-70ef18881754?auto=format&fit=crop&w=900&q=80",
        "overview": "A large private university with flexible academic paths, broad engineering intake, and strong recruiter participation.",
        "highlights": ["Choice-based credit system", "Large recruiter pool", "Modern labs and hostels"],
        "courses": [
            {"name": "B.Tech CSE", "duration": "4 years", "seats": 720, "fees": 780000},
            {"name": "B.Tech ECE", "duration": "4 years", "seats": 480, "fees": 720000},
            {"name": "B.Tech Biotechnology", "duration": "4 years", "seats": 180, "fees": 660000},
        ],
        "reviews": [
            {"author": "Kavya", "rating": 4.2, "text": "The course choices are wide and placements are strong for students who prepare early."},
            {"author": "Nikhil", "rating": 4.1, "text": "Campus infrastructure is a major plus, though competition is high because of large batches."},
        ],
        "cutoffs": {"VITEEE": 18000, "JEE Main": 72000},
    },
    {
        "name": "Manipal Institute of Technology",
        "slug": "mit-manipal",
        "city": "Manipal",
        "state": "Karnataka",
        "type": "Private",
        "programs": ["Engineering", "Data Science", "Aerospace"],
        "fees": 1320000,
        "rating": 4.4,
        "avg_package": 1050000,
        "highest_package": 5100000,
        "image": "https://images.unsplash.com/photo-1517486808906-6ca8b3f04846?auto=format&fit=crop&w=900&q=80",
        "overview": "A well-known private institute with a polished campus experience, industry-facing curriculum, and active student community.",
        "highlights": ["Strong interdisciplinary electives", "Active student projects", "Global exchange options"],
        "courses": [
            {"name": "B.Tech Computer Science", "duration": "4 years", "seats": 240, "fees": 1320000},
            {"name": "B.Tech Aerospace", "duration": "4 years", "seats": 90, "fees": 1240000},
            {"name": "B.Tech Data Science", "duration": "4 years", "seats": 180, "fees": 1300000},
        ],
        "reviews": [
            {"author": "Aarav", "rating": 4.3, "text": "Great campus and exposure. It rewards students who use the project ecosystem well."},
            {"author": "Ira", "rating": 4.5, "text": "Faculty support for research and hackathons was better than I expected."},
        ],
        "cutoffs": {"MET": 7500, "JEE Main": 68000, "KCET": 9000},
    },
    {
        "name": "SRM Institute of Science and Technology",
        "slug": "srm-ist",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "type": "Private",
        "programs": ["Engineering", "Management", "Medicine"],
        "fees": 1000000,
        "rating": 4.0,
        "avg_package": 750000,
        "highest_package": 5200000,
        "image": "https://images.unsplash.com/photo-1498243691581-b145c3f54a5a?auto=format&fit=crop&w=900&q=80",
        "overview": "A multidisciplinary private university with broad course availability, large campus scale, and active placement operations.",
        "highlights": ["Multiple departments on one campus", "Good industry events", "Wide range of electives"],
        "courses": [
            {"name": "B.Tech CSE", "duration": "4 years", "seats": 600, "fees": 1000000},
            {"name": "B.Tech AI and ML", "duration": "4 years", "seats": 240, "fees": 1040000},
            {"name": "BBA", "duration": "3 years", "seats": 160, "fees": 420000},
        ],
        "reviews": [
            {"author": "Harini", "rating": 3.9, "text": "Good choice when you want campus scale and many course combinations."},
            {"author": "Dev", "rating": 4.0, "text": "Placement preparation needs self-effort, but recruiters do visit in large numbers."},
        ],
        "cutoffs": {"SRMJEEE": 23000, "JEE Main": 90000},
    },
    {
        "name": "Delhi Technological University",
        "slug": "dtu-delhi",
        "city": "New Delhi",
        "state": "Delhi",
        "type": "Government",
        "programs": ["Engineering", "Design", "Management"],
        "fees": 780000,
        "rating": 4.5,
        "avg_package": 1510000,
        "highest_package": 8200000,
        "image": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=900&q=80",
        "overview": "A respected Delhi engineering university with strong tech placements, urban access, and mature student societies.",
        "highlights": ["Strong Delhi NCR industry access", "Competitive tech placements", "Rich society culture"],
        "courses": [
            {"name": "B.Tech Computer Engineering", "duration": "4 years", "seats": 300, "fees": 780000},
            {"name": "B.Tech IT", "duration": "4 years", "seats": 180, "fees": 780000},
            {"name": "B.Des", "duration": "4 years", "seats": 60, "fees": 720000},
        ],
        "reviews": [
            {"author": "Ritika", "rating": 4.4, "text": "The location helps a lot with internships and off-campus opportunities."},
            {"author": "Kabir", "rating": 4.6, "text": "Peer group and coding culture are major strengths."},
        ],
        "cutoffs": {"JEE Main": 16500, "JEE Advanced": 36000},
    },
    {
        "name": "PES University",
        "slug": "pes-university",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "Private",
        "programs": ["Engineering", "Data Science", "Management"],
        "fees": 1640000,
        "rating": 4.2,
        "avg_package": 1150000,
        "highest_package": 6400000,
        "image": "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?auto=format&fit=crop&w=900&q=80",
        "overview": "A Bengaluru private university popular for computer science, applied projects, and access to the city technology ecosystem.",
        "highlights": ["Bengaluru tech exposure", "Project-heavy curriculum", "Good CSE placement pipeline"],
        "courses": [
            {"name": "B.Tech CSE", "duration": "4 years", "seats": 720, "fees": 1640000},
            {"name": "B.Tech ECE", "duration": "4 years", "seats": 240, "fees": 1480000},
            {"name": "BBA", "duration": "3 years", "seats": 220, "fees": 720000},
        ],
        "reviews": [
            {"author": "Sahana", "rating": 4.1, "text": "Great for students who want Bengaluru access and structured academics."},
            {"author": "Varun", "rating": 4.2, "text": "Placements are especially strong for CSE and related branches."},
        ],
        "cutoffs": {"KCET": 3200, "PESSAT": 4800, "JEE Main": 62000},
    },
    {
        "name": "Lovely Professional University",
        "slug": "lpu",
        "city": "Phagwara",
        "state": "Punjab",
        "type": "Private",
        "programs": ["Engineering", "Management", "Design", "Law"],
        "fees": 960000,
        "rating": 3.9,
        "avg_package": 660000,
        "highest_package": 3000000,
        "image": "https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&w=900&q=80",
        "overview": "A large private university with broad course coverage, scholarship-led admissions, and an expansive residential campus.",
        "highlights": ["Very wide program catalog", "Scholarship options", "Large residential campus"],
        "courses": [
            {"name": "B.Tech CSE", "duration": "4 years", "seats": 900, "fees": 960000},
            {"name": "B.Des UX Design", "duration": "4 years", "seats": 80, "fees": 720000},
            {"name": "BBA", "duration": "3 years", "seats": 300, "fees": 540000},
        ],
        "reviews": [
            {"author": "Gurpreet", "rating": 3.8, "text": "Best fit when scholarships and course flexibility are top priorities."},
            {"author": "Tanvi", "rating": 3.9, "text": "Campus life is active and placement outcomes vary by branch."},
        ],
        "cutoffs": {"LPUNEST": 35000, "JEE Main": 130000},
    },
    {
        "name": "Christ University",
        "slug": "christ-university",
        "city": "Bengaluru",
        "state": "Karnataka",
        "type": "Private",
        "programs": ["Management", "Commerce", "Law", "Arts"],
        "fees": 540000,
        "rating": 4.1,
        "avg_package": 650000,
        "highest_package": 2200000,
        "image": "https://images.unsplash.com/photo-1568792923760-d70635a89fdc?auto=format&fit=crop&w=900&q=80",
        "overview": "A popular multidisciplinary university known for management, commerce, law, and an organized urban campus experience.",
        "highlights": ["Strong commerce and management brand", "Central Bengaluru access", "Structured campus processes"],
        "courses": [
            {"name": "BBA", "duration": "3 years", "seats": 420, "fees": 540000},
            {"name": "B.Com Honours", "duration": "3 years", "seats": 360, "fees": 390000},
            {"name": "BA LLB", "duration": "5 years", "seats": 180, "fees": 940000},
        ],
        "reviews": [
            {"author": "Joel", "rating": 4.0, "text": "Very disciplined academic environment and excellent city exposure."},
            {"author": "Manya", "rating": 4.2, "text": "The peer group and clubs make it a strong non-engineering option."},
        ],
        "cutoffs": {"CUET": 8500, "CLAT": 11500},
    },
    {
        "name": "Symbiosis Institute of Business Management Pune",
        "slug": "sibm-pune",
        "city": "Pune",
        "state": "Maharashtra",
        "type": "Private",
        "programs": ["Management"],
        "fees": 2400000,
        "rating": 4.4,
        "avg_package": 2600000,
        "highest_package": 4900000,
        "image": "https://images.unsplash.com/photo-1556761175-b413da4baf72?auto=format&fit=crop&w=900&q=80",
        "overview": "A leading private business school with a premium MBA experience, strong corporate ties, and competitive placements.",
        "highlights": ["Premium MBA brand", "Strong corporate interface", "High average package"],
        "courses": [
            {"name": "MBA", "duration": "2 years", "seats": 180, "fees": 2400000},
            {"name": "MBA Innovation", "duration": "2 years", "seats": 60, "fees": 2200000},
            {"name": "Executive MBA", "duration": "2.5 years", "seats": 80, "fees": 720000},
        ],
        "reviews": [
            {"author": "Pranav", "rating": 4.5, "text": "A polished MBA experience with strong placement preparation."},
            {"author": "Nisha", "rating": 4.3, "text": "The fee is high, but corporate exposure and alumni access are valuable."},
        ],
        "cutoffs": {"SNAP": 1400, "CAT": 4500, "XAT": 5200},
    },
]


SUPPLEMENTAL_IMAGES = [
    "https://images.unsplash.com/photo-1592280771190-3e2e4d571952?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1564981797816-1043664bf78d?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1571260899304-425eee4c7efc?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=900&q=80",
    "https://images.unsplash.com/photo-1519389950473-47ba0277781c?auto=format&fit=crop&w=900&q=80",
]


SUPPLEMENTAL_DATA = [
    ("Andhra University College of Engineering", "andhra-university-engineering", "Visakhapatnam", "Andhra Pradesh", "Government", ["Engineering", "Data Science"], 520000, 4.2, 700000, 2800000, 78000),
    ("National Institute of Technology Arunachal Pradesh", "nit-arunachal-pradesh", "Yupia", "Arunachal Pradesh", "Government", ["Engineering"], 590000, 4.0, 760000, 2600000, 92000),
    ("Assam Engineering College", "assam-engineering-college", "Guwahati", "Assam", "Government", ["Engineering"], 360000, 4.0, 620000, 1800000, 105000),
    ("National Institute of Technology Patna", "nit-patna", "Patna", "Bihar", "Government", ["Engineering", "Architecture"], 610000, 4.2, 900000, 4300000, 36000),
    ("National Institute of Technology Raipur", "nit-raipur", "Raipur", "Chhattisgarh", "Government", ["Engineering"], 600000, 4.1, 870000, 5500000, 42000),
    ("Goa University", "goa-university", "Panaji", "Goa", "Government", ["Engineering", "Management", "Science"], 420000, 3.9, 560000, 1600000, 118000),
    ("Dhirubhai Ambani Institute of ICT", "daiict-gandhinagar", "Gandhinagar", "Gujarat", "Private", ["Engineering", "Data Science"], 920000, 4.4, 1700000, 8200000, 18000),
    ("National Institute of Technology Kurukshetra", "nit-kurukshetra", "Kurukshetra", "Haryana", "Government", ["Engineering"], 620000, 4.3, 1250000, 6200000, 26000),
    ("Indian Institute of Technology Mandi", "iit-mandi", "Mandi", "Himachal Pradesh", "Government", ["Engineering", "Data Science"], 820000, 4.5, 2200000, 6000000, 7200),
    ("Birla Institute of Technology Mesra", "bit-mesra", "Ranchi", "Jharkhand", "Private", ["Engineering", "Management"], 1350000, 4.2, 1150000, 5100000, 34000),
    ("College of Engineering Trivandrum", "cet-trivandrum", "Thiruvananthapuram", "Kerala", "Government", ["Engineering", "Architecture"], 380000, 4.2, 720000, 3300000, 68000),
    ("Maulana Azad National Institute of Technology", "manit-bhopal", "Bhopal", "Madhya Pradesh", "Government", ["Engineering", "Architecture"], 620000, 4.3, 1180000, 8200000, 28000),
    ("Manipur Institute of Technology", "manipur-institute-technology", "Imphal", "Manipur", "Government", ["Engineering"], 410000, 3.8, 500000, 1300000, 132000),
    ("North-Eastern Hill University", "nehu-shillong", "Shillong", "Meghalaya", "Government", ["Engineering", "Management", "Science"], 450000, 3.9, 560000, 1500000, 125000),
    ("Mizoram University", "mizoram-university", "Aizawl", "Mizoram", "Government", ["Engineering", "Management"], 390000, 3.8, 500000, 1400000, 138000),
    ("National Institute of Technology Nagaland", "nit-nagaland", "Dimapur", "Nagaland", "Government", ["Engineering"], 580000, 3.9, 670000, 1800000, 98000),
    ("National Institute of Technology Rourkela", "nit-rourkela", "Rourkela", "Odisha", "Government", ["Engineering", "Management"], 640000, 4.5, 1380000, 8300000, 18000),
    ("Malaviya National Institute of Technology Jaipur", "mnit-jaipur", "Jaipur", "Rajasthan", "Government", ["Engineering", "Architecture"], 650000, 4.4, 1270000, 6400000, 21000),
    ("Sikkim Manipal Institute of Technology", "sikkim-manipal-institute-technology", "Majitar", "Sikkim", "Private", ["Engineering", "Management"], 980000, 3.9, 610000, 2400000, 115000),
    ("International Institute of Information Technology Hyderabad", "iiit-hyderabad", "Hyderabad", "Telangana", "Private", ["Engineering", "Data Science"], 1440000, 4.7, 3050000, 7400000, 3500),
    ("National Institute of Technology Agartala", "nit-agartala", "Agartala", "Tripura", "Government", ["Engineering"], 590000, 4.0, 760000, 5200000, 62000),
    ("Banaras Hindu University", "banaras-hindu-university", "Varanasi", "Uttar Pradesh", "Government", ["Engineering", "Medicine", "Arts"], 470000, 4.5, 1050000, 4500000, 25000),
    ("Graphic Era University", "graphic-era-university", "Dehradun", "Uttarakhand", "Private", ["Engineering", "Data Science", "Management"], 1180000, 4.0, 730000, 4800000, 76000),
    ("Jadavpur University", "jadavpur-university", "Kolkata", "West Bengal", "Government", ["Engineering", "Arts", "Science"], 240000, 4.6, 1100000, 5800000, 12000),
    ("Dr. B. R. Ambedkar Institute of Technology", "dbrait-port-blair", "Port Blair", "Andaman and Nicobar Islands", "Government", ["Engineering"], 330000, 3.8, 420000, 1100000, 145000),
    ("Panjab University", "panjab-university", "Chandigarh", "Chandigarh", "Government", ["Engineering", "Law", "Management"], 520000, 4.2, 710000, 2300000, 68000),
    ("Government Polytechnic Daman", "government-polytechnic-daman", "Daman", "Dadra and Nagar Haveli and Daman and Diu", "Government", ["Engineering"], 180000, 3.7, 360000, 900000, 155000),
    ("National Institute of Technology Srinagar", "nit-srinagar", "Srinagar", "Jammu and Kashmir", "Government", ["Engineering"], 610000, 4.1, 840000, 3200000, 56000),
    ("University of Ladakh", "university-of-ladakh", "Leh", "Ladakh", "Government", ["Science", "Arts", "Management"], 260000, 3.8, 380000, 900000, 160000),
    ("Government Jawaharlal Nehru College", "gjn-college-lakshadweep", "Kadmat", "Lakshadweep", "Government", ["Arts", "Science", "Commerce"], 160000, 3.7, 320000, 800000, 175000),
    ("Pondicherry University", "pondicherry-university", "Puducherry", "Puducherry", "Government", ["Engineering", "Management", "Science"], 430000, 4.1, 650000, 2000000, 95000),
]


def make_courses(programs, fees):
    course_names = {
        "Engineering": "B.Tech Computer Science",
        "Data Science": "B.Tech Data Science",
        "Architecture": "B.Arch",
        "Management": "MBA",
        "Science": "B.Sc Applied Sciences",
        "Arts": "BA Honours",
        "Commerce": "B.Com Honours",
        "Law": "BA LLB",
        "Medicine": "MBBS",
    }
    courses = []
    for index, program in enumerate(programs[:3]):
        courses.append(
            {
                "name": course_names.get(program, f"{program} Program"),
                "duration": "2 years" if program == "Management" else "5 years" if program in ["Architecture", "Law", "Medicine"] else "4 years" if program in ["Engineering", "Data Science"] else "3 years",
                "seats": max(40, 180 - index * 35),
                "fees": max(90000, int(fees * (1 - index * 0.08))),
            }
        )
    return courses


def make_cutoffs(programs, rank):
    if "Management" in programs and "Engineering" not in programs:
        return {"CAT": max(900, rank // 12), "CUET": rank}
    if "Law" in programs and "Engineering" not in programs:
        return {"CUET": rank, "CLAT": max(1000, rank // 10)}
    return {"JEE Main": rank, "CUET": rank + 18000}


def build_supplemental_colleges():
    colleges = []
    for index, row in enumerate(SUPPLEMENTAL_DATA):
        name, slug, city, state, college_type, programs, fees, rating, avg_package, highest_package, rank = row
        colleges.append(
            {
                "name": name,
                "slug": slug,
                "city": city,
                "state": state,
                "type": college_type,
                "programs": programs,
                "fees": fees,
                "rating": rating,
                "avg_package": avg_package,
                "highest_package": highest_package,
                "image": SUPPLEMENTAL_IMAGES[index % len(SUPPLEMENTAL_IMAGES)],
                "overview": f"{name} is a {college_type.lower()} institution in {city}, {state}, included to give the discovery dataset complete state and union territory coverage.",
                "highlights": [f"{state} coverage", "Database-backed listing", "Comparable fee and placement data"],
                "courses": make_courses(programs, fees),
                "reviews": [
                    {"author": "Student review", "rating": round(rating - 0.1, 1), "text": "Useful option for students comparing location, budget, and program fit."},
                    {"author": "Alumni note", "rating": rating, "text": "The best fit depends on branch choice, placement goals, and campus preference."},
                ],
                "cutoffs": make_cutoffs(programs, rank),
            }
        )
    return colleges


COLLEGES.extend(build_supplemental_colleges())


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        DROP TABLE IF EXISTS saved_comparisons;
        DROP TABLE IF EXISTS saved_colleges;
        DROP TABLE IF EXISTS reviews;
        DROP TABLE IF EXISTS cutoffs;
        DROP TABLE IF EXISTS courses;
        DROP TABLE IF EXISTS colleges;
        DROP TABLE IF EXISTS users;

        CREATE TABLE colleges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            type TEXT NOT NULL,
            programs TEXT NOT NULL,
            fees INTEGER NOT NULL,
            rating REAL NOT NULL,
            avg_package INTEGER NOT NULL,
            highest_package INTEGER NOT NULL,
            image TEXT NOT NULL,
            overview TEXT NOT NULL,
            highlights TEXT NOT NULL
        );

        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            duration TEXT NOT NULL,
            seats INTEGER NOT NULL,
            fees INTEGER NOT NULL,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        );

        CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            rating REAL NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        );

        CREATE TABLE cutoffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_id INTEGER NOT NULL,
            exam TEXT NOT NULL,
            closing_rank INTEGER NOT NULL,
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        );

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE saved_colleges (
            user_id INTEGER NOT NULL,
            college_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, college_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (college_id) REFERENCES colleges(id)
        );

        CREATE TABLE saved_comparisons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            college_ids TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """
    )

    for college in COLLEGES:
        cur = conn.execute(
            """
            INSERT INTO colleges
            (name, slug, city, state, type, programs, fees, rating, avg_package, highest_package, image, overview, highlights)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                college["name"],
                college["slug"],
                college["city"],
                college["state"],
                college["type"],
                json.dumps(college["programs"]),
                college["fees"],
                college["rating"],
                college["avg_package"],
                college["highest_package"],
                college["image"],
                college["overview"],
                json.dumps(college["highlights"]),
            ),
        )
        college_id = cur.lastrowid
        for course in college["courses"]:
            conn.execute(
                "INSERT INTO courses (college_id, name, duration, seats, fees) VALUES (?, ?, ?, ?, ?)",
                (college_id, course["name"], course["duration"], course["seats"], course["fees"]),
            )
        for review in college["reviews"]:
            conn.execute(
                "INSERT INTO reviews (college_id, author, rating, text) VALUES (?, ?, ?, ?)",
                (college_id, review["author"], review["rating"], review["text"]),
            )
        for exam, rank in college["cutoffs"].items():
            conn.execute(
                "INSERT INTO cutoffs (college_id, exam, closing_rank) VALUES (?, ?, ?)",
                (college_id, exam, rank),
            )

    conn.commit()
    conn.close()
    print(f"Seeded {len(COLLEGES)} colleges into {DB_PATH}")


if __name__ == "__main__":
    main()
