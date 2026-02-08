# 🧪 QUICK TESTING GUIDE

## 5-Minute Verification Tests

---

## ✅ TEST 1: Pathway Visualization
**Time: 30 seconds**

1. Open http://localhost:8000
2. Look at the map
3. Count the lines between buildings

**Expected Result:**
- You should see **17 pathways** (lines) connecting buildings
- All lines should be straight (no curves)
- Buildings: Main Gate, Admin, CSE, Library, Cafeteria, ECE, Sports, Hostel, Medical, Parking

**Visual Check:**
```
Main Gate (1) connects to: Admin (2), CSE (3), Parking (10)
CSE (3) connects to: Admin (2), Library (4), ECE (6), Medical (9), Main Gate (1)
Cafeteria (5) connects to: Library (4), ECE (6), Sports (7), Hostel (8)
Sports (7) connects to: Cafeteria (5), ECE (6)
Hostel (8) connects to: Parking (10), ECE (6), Cafeteria (5)
```

---

## ✅ TEST 2: Route Finding (THE BIG ONE)
**Time: 1 minute**

### Test Case: Sports Complex → Hostel Block A

1. Select **Start:** Sports Complex (Building 7)
2. Select **End:** Hostel Block A (Building 8)
3. Click **"Find Route"**

**Expected Result:**
```
Route: Sports Complex → ECE Block → Hostel Block A
Distance: 430 meters
Path: 7 → 6 → 8
```

**Why this route?**
- Sports → ECE → Hostel = 280m + 150m = **430m** ✅ SHORTEST
- Sports → Cafeteria → Hostel = 320m + 160m = 480m (longer)

**Visual Check:**
- Green highlighted path on map
- Shows 3 buildings in sequence
- Displays total distance

---

## ✅ TEST 3: Evacuation Planning
**Time: 1 minute**

1. Select **Start:** Hostel Block A
2. Click **"Evacuation Planning"** button

**Expected Result:**
```
Evacuation Route to Main Gate:
Step 1: Hostel Block A → Parking Area
Step 2: Parking Area → Main Gate
Total: 2 steps
```

**Visual Check:**
- Shows step-by-step table
- Arrows between buildings
- Final message: "Exit campus through Main Gate"

---

## ✅ TEST 4: Block Pathway
**Time: 1 minute**

1. Scroll to **Admin Panel**
2. Enter Building 1: **6** (ECE Block)
3. Enter Building 2: **7** (Sports Complex)
4. Click **"Block Pathway"**

**Expected Result:**
- Pathway 6-7 turns **RED DOTTED** line
- Shows up in "Blocked Pathways" list
- Route finding avoids this path

**Test Route Again:**
Now try: Sports Complex → Hostel Block A

**New Expected Result:**
```
Route: Sports Complex → Cafeteria → Hostel Block A
Distance: 480 meters
Path: 7 → 5 → 8
```
(Because ECE route is blocked!)

**Unblock It:**
1. Click **"Unblock"** button next to the blocked pathway
2. Line returns to blue
3. Original route works again

---

## ✅ TEST 5: Connectivity Analysis
**Time: 30 seconds**

1. Select **Start:** Main Gate
2. Click **"Connectivity Analysis"**

**Expected Result:**
```
Reachable Buildings: 10/10
All buildings connected!

Distance Layers:
- Distance 0: Main Gate
- Distance 1: Admin Office, CSE Block, Parking Area
- Distance 2: Library, Medical Center, Hostel Block A
- Distance 3: Cafeteria, ECE Block
- Distance 4: Sports Complex
```

---

## ✅ TEST 6: Network Resilience
**Time: 30 seconds**

1. Click **"Network Resilience"** button

**Expected Result:**
```
Resilience Score: 65-85/100 (Good/Excellent)
Connected Components: 1
Critical Nodes: Main Gate, CSE Block (if any)
Risk Assessment: Low/Medium
```

---

## 🔍 VISUAL PATHWAY CHECK

### Count These on the Map:

**From Main Gate (1):**
- → Admin Office ✅
- → CSE Block ✅
- → Parking Area ✅
Total: 3 pathways

**From CSE Block (3):**
- → Main Gate ✅
- → Admin Office ✅
- → Library ✅
- → ECE Block ✅
- → Medical Center ✅
Total: 5 pathways

**From Cafeteria (5):**
- → Library ✅
- → ECE Block ✅
- → Sports Complex ✅
- → Hostel Block A ✅
Total: 4 pathways

**From Hostel (8):**
- → Parking Area ✅
- → ECE Block ✅
- → Cafeteria ✅
Total: 3 pathways

**Grand Total: 17 pathways** (counting each only once)

---

## 🚨 TROUBLESHOOTING

### Issue: Route not showing
**Fix:** Refresh browser (Ctrl + F5)

### Issue: Pathways look wrong
**Fix:** 
1. Check browser console for errors (F12)
2. Restart backend server
3. Hard refresh frontend (Ctrl + Shift + R)

### Issue: Block pathway not working
**Fix:**
1. Check if backend running on port 5000
2. Check browser console for CORS errors
3. Verify building IDs are correct (1-10)

---

## ✅ QUICK CHECKLIST

After running these tests, check:

- [ ] 17 pathways visible on map
- [ ] Sports → Hostel = 430m (via ECE)
- [ ] Evacuation shows route TO Main Gate
- [ ] Block pathway turns line red
- [ ] Unblock returns line to blue
- [ ] Connectivity shows all 10 buildings
- [ ] All buttons respond when clicked
- [ ] No errors in browser console (F12)

---

## 🎯 ALL TESTS PASS?

**✅ SYSTEM FULLY FUNCTIONAL!**

You now have a working Smart Campus Route Planner with:
- ✅ Correct graph structure
- ✅ Accurate shortest path finding
- ✅ Working analysis features
- ✅ Functional admin controls
- ✅ Clean visualization

---

**Ready for demo and submission!** 🚀
