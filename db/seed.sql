-- Hokie House Swiper demo data. Load after schema.sql.
-- Complexes and addresses are real Blacksburg student housing (from Virginia Tech's
-- off-campus housing listings). Floor plans, per-person rents, Commutes and Amenities
-- are approximate demo data: always confirm current details with each Complex.

USE hokie_house_swiper;

INSERT INTO complex (complex_id, name, address, commute) VALUES
    (1, 'Turner NW',                         '208 Turner St NW, Blacksburg, VA 24060', 'Walk to campus'),
    (2, 'Tech Terrace',                      '301-307 Webb St, Blacksburg, VA 24060',  'Walk to campus'),
    (3, 'South Main 701',                    '701 S Main St, Blacksburg, VA 24060',    'Walk to campus'),
    (4, 'Foxridge',                          '750 Hethwood Blvd, Blacksburg, VA 24060', 'Bus route'),
    (5, 'The Edge',                          '321 Edge Way, Blacksburg, VA 24060',     'Bus route'),
    (6, 'Terrace View',                      '413 Hunt Club Rd, Blacksburg, VA 24060', 'Bus route'),
    (7, 'Collegiate Suites & Hunters Ridge', '1310 Henry Ln, Blacksburg, VA 24060',    'Bus route'),
    (8, 'Pheasant Run',                      'Pheasant Run Dr, Blacksburg, VA 24060',  'Car needed');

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
    (30, 8, '4x2',               4, 2.0,  430.00, 'Four-bedroom, the cheapest per person in the Catalog.');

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
    (27, 1), (27, 5), (28, 1), (28, 5), (29, 1), (29, 5), (30, 1), (30, 5);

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
