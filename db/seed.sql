-- Hokie House Swiper demo data. Load after schema.sql.
-- Complexes and addresses are real Blacksburg student housing (from Virginia Tech's
-- off-campus housing listings). The houses and duplexes are listed by street only,
-- since they stand for the many single rentals there, not one real home. Floor plans, per-person rents, Commutes and Amenities
-- are approximate demo data: always confirm current details with each Complex.

USE hokie_house_swiper;

INSERT INTO complex (complex_id, name, address, commute, home_type) VALUES
    (1, 'Turner NW',                         '208 Turner St NW, Blacksburg, VA 24060', 'Walk to campus', 'Apartment'),
    (2, 'Tech Terrace',                      '301-307 Webb St, Blacksburg, VA 24060',  'Walk to campus', 'Apartment'),
    (3, 'South Main 701',                    '701 S Main St, Blacksburg, VA 24060',    'Walk to campus', 'Apartment'),
    (4, 'Foxridge',                          '750 Hethwood Blvd, Blacksburg, VA 24060', 'Bus route', 'Apartment'),
    (5, 'The Edge',                          '321 Edge Way, Blacksburg, VA 24060',     'Bus route', 'Apartment'),
    (6, 'Terrace View',                      '413 Hunt Club Rd, Blacksburg, VA 24060', 'Bus route', 'Apartment'),
    (7, 'Collegiate Suites & Hunters Ridge', '1310 Henry Ln, Blacksburg, VA 24060',    'Bus route', 'Apartment'),
    (8, 'Pheasant Run',                      'Pheasant Run Dr, Blacksburg, VA 24060',  'Car needed', 'Apartment'),
    (9, 'Oak Manor Townhomes', '100 Huntington Ln, Blacksburg, VA 24060', 'Bus route', 'Townhouse'),
    (10, 'Village at Toms Creek', 'Village Way, Blacksburg, VA 24060', 'Bus route', 'Townhouse'),
    (11, 'Hethwood Townhomes', 'Wellesley Ct, Blacksburg, VA 24060', 'Bus route', 'Townhouse'),
    (12, 'Windsor Hills', '200 Hampton Ct, Blacksburg, VA 24060', 'Bus route', 'Apartment'),
    (13, 'Fourteen35', '1435 Toms Creek Rd, Blacksburg, VA 24060', 'Bus route', 'Apartment'),
    (14, 'Stonegate', '500 Broce Dr, Blacksburg, VA 24060', 'Bus route', 'Apartment'),
    (15, 'The Chase', '421-461 Roanoke St, Blacksburg, VA 24060', 'Walk to campus', 'Apartment'),
    (16, 'Sturbridge Square', '201 Church St, Blacksburg, VA 24060', 'Walk to campus', 'Apartment'),
    (17, 'Houses near downtown', 'Downtown Blacksburg, VA 24060', 'Walk to campus', 'House'),
    (18, 'Murril Ln duplexes', 'Murril Ln, Blacksburg, VA 24060', 'Bus route', 'Duplex'),
    (19, 'Prices Fork Rd houses', 'Prices Fork Rd, Blacksburg, VA 24060', 'Car needed', 'House');

-- Coordinates from OpenStreetMap (Nominatim). Where only a street is known, the point is on that street.
-- Murril Ln isn't in OpenStreetMap, so it has none and is listed as not on the map.
UPDATE complex SET lat = 37.233077, lng = -80.419646 WHERE complex_id = 1 AND name = 'Turner NW';
UPDATE complex SET lat = 37.233769, lng = -80.423653 WHERE complex_id = 2 AND name = 'Tech Terrace';
UPDATE complex SET lat = 37.224879, lng = -80.408716 WHERE complex_id = 3 AND name = 'South Main 701';
UPDATE complex SET lat = 37.215269, lng = -80.453457 WHERE complex_id = 4 AND name = 'Foxridge';
UPDATE complex SET lat = 37.234651, lng = -80.425704 WHERE complex_id = 5 AND name = 'The Edge';
UPDATE complex SET lat = 37.242619, lng = -80.427398 WHERE complex_id = 6 AND name = 'Terrace View';
UPDATE complex SET lat = 37.244635, lng = -80.417760 WHERE complex_id = 7 AND name = 'Collegiate Suites & Hunters Ridge';
UPDATE complex SET lat = 37.248991, lng = -80.418464 WHERE complex_id = 8 AND name = 'Pheasant Run';
UPDATE complex SET lat = 37.221727, lng = -80.448388 WHERE complex_id = 9 AND name = 'Oak Manor Townhomes';
UPDATE complex SET lat = 37.246441, lng = -80.437983 WHERE complex_id = 10 AND name = 'Village at Toms Creek';
UPDATE complex SET lat = 37.213992, lng = -80.455650 WHERE complex_id = 11 AND name = 'Hethwood Townhomes';
UPDATE complex SET lat = 37.239265, lng = -80.398144 WHERE complex_id = 12 AND name = 'Windsor Hills';
UPDATE complex SET lat = 37.244605, lng = -80.430137 WHERE complex_id = 13 AND name = 'Fourteen35';
UPDATE complex SET lat = 37.237639, lng = -80.434492 WHERE complex_id = 14 AND name = 'Stonegate';
UPDATE complex SET lat = 37.228288, lng = -80.415512 WHERE complex_id = 15 AND name = 'The Chase';
UPDATE complex SET lat = 37.229155, lng = -80.412017 WHERE complex_id = 16 AND name = 'Sturbridge Square';
UPDATE complex SET lat = 37.229387, lng = -80.417401 WHERE complex_id = 17 AND name = 'Houses near downtown';
UPDATE complex SET lat = 37.226375, lng = -80.441267 WHERE complex_id = 19 AND name = 'Prices Fork Rd houses';

INSERT INTO amenity (amenity_id, name) VALUES
    (1, 'Pet-friendly'),
    (2, 'Furnished'),
    (3, 'Utilities included'),
    (4, 'In-unit laundry'),
    (5, 'Parking');

INSERT INTO floor_plan (floor_plan_id, complex_id, name, beds, baths, rent, description) VALUES
    (1,  1, 'Furnished Studio',  1, 1.0, 1150.00, 'Studio across from campus. Furniture and utilities included. 12-month lease.'),
    (2,  1, 'Studio Plus',       1, 1.0, 1250.00, 'Larger studio with a full kitchen and in-unit laundry. 12-month lease.'),
    (3,  2, '3x2',               3, 2.0,  725.00, 'Three bedrooms a few minutes from campus. Street parking only.'),
    (4,  2, '4x2',               4, 2.0,  650.00, 'Four bedrooms, two shared baths, close to campus.'),
    (5,  2, '4x2 Renovated',     4, 2.0,  695.00, 'Renovated four-bedroom with new kitchen and in-unit laundry.'),
    (6,  3, 'Studio',            1, 1.0, 1095.00, 'Furnished studio near downtown and campus.'),
    (7,  3, '2x2',               2, 2.0,  875.00, 'Two private bedrooms, each with its own bath. Furnished.'),
    (8,  3, '3x3',               3, 3.0,  795.00, 'Three bedrooms, three baths, furnished, walk to class.'),
    (9,  3, '4x4',               4, 4.0,  760.00, 'Four private bed-and-bath suites, furnished.'),
    (10, 4, '1x1',               1, 1.0, 1050.00, 'One-bedroom apartment. Pets allowed with a fee.'),
    (11, 4, '2x2',               2, 2.0,  640.00, 'Two-bedroom with a dishwasher and patio.'),
    (12, 4, '3x2',               3, 2.0,  560.00, 'Three-bedroom on the Blacksburg Transit line.'),
    (13, 4, '4x2',               4, 2.0,  480.00, 'Four-bedroom townhouse with a shared yard.'),
    (14, 4, '5x3',               5, 3.0,  450.00, 'Five bedrooms for a big group. 12-month lease.'),
    (15, 5, '2x2',               2, 2.0,  830.00, 'Two bed, two bath with in-unit washer and dryer.'),
    (16, 5, '3x3',               3, 3.0,  760.00, 'Three private bed-and-bath suites, furnished.'),
    (17, 5, '4x4',               4, 4.0,  725.00, 'Four private bed-and-bath suites, furnished.'),
    (18, 5, '4x4 Townhome',      4, 4.5,  775.00, 'Townhome with four suites and a half bath downstairs.'),
    (19, 6, '1x1',               1, 1.0,  895.00, 'One-bedroom with utilities included.'),
    (20, 6, '2x2',               2, 2.0,  600.00, 'Two-bedroom with in-unit laundry.'),
    (21, 6, '3x2',               3, 2.0,  545.00, 'Three-bedroom, pets welcome.'),
    (22, 6, '4x2',               4, 2.0,  510.00, 'Four-bedroom with two shared baths.'),
    (23, 7, '1x1',               1, 1.0, 1250.00, 'Furnished one-bedroom with utilities included. 11-month lease.'),
    (24, 7, '2x2',               2, 2.0,  890.00, 'Furnished two-bedroom suite. 11-month lease.'),
    (25, 7, '3x3',               3, 3.0,  820.00, 'Furnished three-bedroom suite. 11-month lease.'),
    (26, 7, '4x4',               4, 4.0,  760.00, 'Furnished four-bedroom suite. 11-month lease.'),
    (27, 8, '1x1',               1, 1.0,  700.00, 'Quiet one-bedroom. You will want a car.'),
    (28, 8, '2x1',               2, 1.0,  520.00, 'Two bedrooms sharing one bath. Pets allowed.'),
    (29, 8, '3x2',               3, 2.0,  480.00, 'Three-bedroom with a private parking spot each.'),
    (30, 8, '4x2',               4, 2.0,  430.00, 'Four-bedroom, the cheapest apartment per person in the Catalog.'),
    (31, 9, '4x3.5 Townhouse', 4, 3.5, 595.00, 'Three-level townhouse with a bath on every floor and a half bath by the kitchen.'),
    (32, 9, '3x2.5 Townhouse', 3, 2.5, 620.00, 'Two-level townhouse with a deck. Washer and dryer included.'),
    (33, 10, '3x2.5 Townhouse', 3, 2.5, 680.00, 'Newer townhouse with a garage spot. 12-month lease.'),
    (34, 10, '4x3.5 End Unit', 4, 3.5, 650.00, 'End-unit townhouse with extra windows and a small yard.'),
    (35, 11, '3x1.5 Townhouse', 3, 1.5, 520.00, 'Older townhouse with a fenced patio. Pets considered.'),
    (36, 11, '4x2.5 Townhouse', 4, 2.5, 495.00, 'Four-bedroom townhouse with two parking spaces.'),
    (37, 12, 'Studio', 1, 1.0, 825.00, 'Studio near shopping and Route 460.'),
    (38, 12, '2x1', 2, 1.0, 610.00, 'Two bedrooms sharing one bath. Pool in summer.'),
    (39, 12, '3x2', 3, 2.0, 540.00, 'Three-bedroom with a balcony.'),
    (40, 13, '2x2', 2, 2.0, 720.00, 'Two private suites, furnished, on the Toms Creek bus line.'),
    (41, 13, '4x4', 4, 4.0, 705.00, 'Four private suites, furnished, with a study lounge downstairs.'),
    (42, 14, '2x2', 2, 2.0, 575.00, 'Two-bedroom with a dishwasher. Bus stop out front.'),
    (43, 14, '3x2', 3, 2.0, 525.00, 'Three-bedroom with in-unit laundry.'),
    (44, 15, '2x1', 2, 1.0, 690.00, 'Two-bedroom a short walk to downtown and the Drillfield.'),
    (45, 15, '3x2', 3, 2.0, 650.00, 'Three-bedroom, walk to class.'),
    (46, 16, '1x1', 1, 1.0, 950.00, 'One-bedroom three blocks from campus.'),
    (47, 16, '2x1', 2, 1.0, 735.00, 'Two-bedroom three blocks from campus.'),
    (48, 17, '4-bedroom house', 4, 2.0, 700.00, 'Whole house with a porch and a yard, rented to a group.'),
    (49, 17, '5-bedroom house', 5, 2.0, 665.00, 'Big older house near downtown. Room for a group of five.'),
    (50, 17, '6-bedroom house', 6, 3.0, 640.00, 'Six bedrooms over three floors. Off-street parking for three cars.'),
    (51, 18, '3x2 Duplex side', 3, 2.0, 560.00, 'One side of a duplex with its own front door and driveway.'),
    (52, 18, '2x1 Duplex side', 2, 1.0, 585.00, 'One side of a duplex with a shared backyard.'),
    (53, 19, '3-bedroom house', 3, 2.0, 480.00, 'Quiet house outside town with a big yard. You will want a car.'),
    (54, 19, '4-bedroom house', 4, 2.0, 445.00, 'Four-bedroom house with a garage, the cheapest house per person.');

-- 1 Pet-friendly, 2 Furnished, 3 Utilities included, 4 In-unit laundry, 5 Parking
INSERT INTO floor_plan_amenity (floor_plan_id, amenity_id) VALUES
    (1, 2), (1, 3),
    (2, 2), (2, 3), (2, 4),
    (5, 4),
    (6, 2), (6, 3),
    (7, 2), (7, 4), (8, 2), (8, 4), (9, 2), (9, 4),
    (10, 1), (10, 5), (11, 1), (11, 5), (12, 1), (12, 5), (13, 1), (13, 5), (14, 1), (14, 5),
    (15, 4), (15, 5), (16, 2), (16, 4), (16, 5), (17, 2), (17, 4), (17, 5), (18, 2), (18, 4), (18, 5),
    (19, 3), (19, 5), (20, 4), (20, 5), (21, 1), (21, 5), (22, 5),
    (23, 2), (23, 3), (23, 4), (23, 5), (24, 2), (24, 3), (24, 4), (24, 5),
    (25, 2), (25, 3), (25, 4), (25, 5), (26, 2), (26, 3), (26, 4), (26, 5),
    (27, 1), (27, 5), (28, 1), (28, 5), (29, 1), (29, 5), (30, 1), (30, 5),
    (31, 4), (31, 5),
    (32, 4), (32, 5),
    (33, 4), (33, 5),
    (34, 1), (34, 4), (34, 5),
    (35, 1), (35, 5),
    (36, 4), (36, 5),
    (37, 3), (37, 5),
    (38, 1), (38, 5),
    (39, 1), (39, 5),
    (40, 2), (40, 4), (40, 5),
    (41, 2), (41, 3), (41, 4), (41, 5),
    (42, 4), (42, 5),
    (43, 4), (43, 5),
    (44, 3),
    (45, 3), (45, 4),
    (46, 3),
    (47, 3),
    (48, 1), (48, 4), (48, 5),
    (49, 4), (49, 5),
    (50, 4), (50, 5),
    (51, 1), (51, 4), (51, 5),
    (52, 1), (52, 5),
    (53, 1), (53, 5),
    (54, 1), (54, 4), (54, 5);

INSERT INTO student (student_id, display_name) VALUES
    (1, 'Alex'),
    (2, 'Jordan'),
    (3, 'Sam');

-- Alex and Jordan both Like 4, 12 and 17 (a Roommate match of three plans).
-- Jordan and Sam both Like 22. Alex and Sam have nothing in common.
INSERT INTO swipe (student_id, floor_plan_id, verdict) VALUES
    (1, 4, 'Like'), (1, 12, 'Like'), (1, 17, 'Like'), (1, 9, 'Like'), (1, 2, 'Like'),
    (1, 30, 'Pass'), (1, 23, 'Pass'), (1, 22, 'Pass'),
    (2, 4, 'Like'), (2, 12, 'Like'), (2, 17, 'Like'), (2, 22, 'Like'), (2, 14, 'Like'),
    (2, 1, 'Pass'), (2, 9, 'Pass'),
    (3, 22, 'Like'), (3, 30, 'Like'), (3, 28, 'Like'), (3, 13, 'Like'),
    (3, 4, 'Pass'), (3, 17, 'Pass'), (3, 2, 'Pass');

-- One House hunt with all three. Alex and Jordan have set budgets; Sam has not.
-- Sam passed on 4 and 17, which Alex and Jordan both Liked.
INSERT INTO house_hunt (hunt_id, name) VALUES (1, 'The Hokie house');
INSERT INTO hunt_member (student_id, hunt_id, max_rent) VALUES
    (1, 1, 700), (2, 1, 650), (3, 1, NULL);
