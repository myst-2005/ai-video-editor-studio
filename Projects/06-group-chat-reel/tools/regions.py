# Region variants. Slot colours stay the same (orange, teal, pink, yellow) so every version shares one look.
COL = ["#FF8A3D", "#2EC4B6", "#FF5C8A", "#FFC93C"]

# extra icons (24x24 stroke)
ICONS = {
 "pill": '<g transform="rotate(-40 12 12)"><rect x="3" y="8.5" width="18" height="7" rx="3.5"/><path d="M12 8.5v7"/></g>',
 "dumbbell": '<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11"/>',
 "car": '<path d="M3 15.5v-3l2-4.5h14l2 4.5v3z"/><circle cx="7.5" cy="16.5" r="1.8"/><circle cx="16.5" cy="16.5" r="1.8"/><path d="M3 12.5h18"/>',
 "cup": '<path d="M4 9h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 10.5h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M8 3.5c0 1.5 1.5 1.5 1.5 3M12 3.5c0 1.5 1.5 1.5 1.5 3"/>',
 "scissors": '<circle cx="6" cy="6.5" r="2.8"/><circle cx="6" cy="17.5" r="2.8"/><path d="M8.3 8.2 20 18M8.3 15.8 20 6"/>',
 "hardhat": '<path d="M3 17.5h18M5 17.5v-3a7 7 0 0 1 14 0v3"/><path d="M10 7.8V5.5h4v2.3"/>',
 "key": '<circle cx="7.5" cy="12" r="4"/><path d="M11.5 12H21M17.5 12v3M20.5 12v2.5"/>',
 "tooth": '<path d="M7 3.5c-2.5 0-4 2-4 4.5 0 3 1.5 4.5 2 7 .5 2.5 1 5.5 2.5 5.5s1.5-3.5 2.5-5.5c.4-.8 1.6-.8 2 0 1 2 1 5.5 2.5 5.5s2-3 2.5-5.5c.5-2.5 2-4 2-7 0-2.5-1.5-4.5-4-4.5-2 0-3 1-5 1s-3-1-5-1z"/>',
 "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
}

# vo: (start, end) of the region's "needs you" line inside assets/vo-takes/region_a.mp3
REGIONS = {
 "master": dict(
   file="MYST_GroupChat_Master_45s.mp4",
   biz=[("rest", "The Restaurant", "rest", "Sales down 12% this week"), ("estate", "Real Estate", "home", "Client waiting since Monday"),
        ("cloth", "Clothing Brand", "shirt", "Out of stock: size M"), ("logi", "Logistics", "truck", "Driver delayed 3 hours")],
   extra=["Chef called in sick", "Contract needs signing", "Supplier invoice overdue", "Fuel costs up 9%", "Refund request: table 7", "Website down?"],
   tiles=[("Restaurant", "Sales +8%"), ("Real Estate", "3 viewings today"), ("Clothing", "Stock restocked"), ("Logistics", "All on time")],
   objs=["plate", "house", "shirt", "truck"], vo=None),
 "uae": dict(
   file="MYST_GroupChat_UAE_45s.mp4",
   biz=[("pharm", "Pharmacy", "pill", "Prescription stock low"), ("gym", "Gym", "dumbbell", "12 memberships expiring"),
        ("wash", "Car Wash", "car", "9 cars waiting in the queue"), ("estate", "Real Estate", "home", "Client waiting since Monday")],
   extra=["Pharmacist called in sick", "Trainer quit today", "Water bill doubled", "Contract needs signing", "Refund request", "Card machine down"],
   tiles=[("Pharmacy", "Stock reordered"), ("Gym", "18 renewals"), ("Car Wash", "120 cars today"), ("Real Estate", "3 viewings today")],
   objs=["capsule", "dumbbell", "car", "house"], vo=(2.30, 8.72)),
 "uk": dict(
   file="MYST_GroupChat_UK_45s.mp4",
   biz=[("cafe", "Café", "cup", "Barista called in sick"), ("salon", "Salon", "scissors", "3 no-shows today"),
        ("build", "Construction", "hardhat", "Site delayed: rain"), ("let", "Lettings", "key", "Tenant reported a leak")],
   extra=["Milk delivery missed", "Stylist off sick", "Materials over budget", "Rent overdue: flat 2", "Refund request", "Card machine down"],
   tiles=[("Café", "Sales +6%"), ("Salon", "Fully booked"), ("Construction", "On schedule"), ("Lettings", "All rent in")],
   objs=["cup", "scissors", "hardhat", "key"], vo=(8.82, 14.98)),
 "us": dict(
   file="MYST_GroupChat_US_45s.mp4",
   biz=[("rest", "Restaurant", "rest", "Sales down 12% this week"), ("auto", "Auto Repair", "wrench", "Parts on back order"),
        ("dental", "Dental Clinic", "tooth", "4 cancellations today"), ("prop", "Property", "home", "Rent overdue: unit 4B")],
   extra=["Chef called in sick", "Mechanic quit today", "Insurance claim denied", "Tenant reported a leak", "Refund request: table 7", "Website down?"],
   tiles=[("Restaurant", "Sales +8%"), ("Auto Repair", "Parts arrived"), ("Dental", "Schedule full"), ("Property", "Rent collected")],
   objs=["plate", "wrench", "tooth", "house"], vo=(15.06, 21.12)),
}
