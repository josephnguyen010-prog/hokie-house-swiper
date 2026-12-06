-- Upgrade an existing hokie_house_swiper database to add home types and the new places
-- (townhouses, houses, duplexes and more apartments) without touching Students or Swipes.
-- Run once:  docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-home-types.sql
-- A fresh setup does not need this: schema.sql and seed.sql already include it.

ALTER TABLE complex ADD COLUMN home_type ENUM('Apartment', 'Townhouse', 'House', 'Duplex') NOT NULL DEFAULT 'Apartment';
UPDATE floor_plan SET description = 'Four-bedroom, the cheapest apartment per person in the Catalog.' WHERE floor_plan_id = 30;

INSERT INTO complex (complex_id, name, address, commute, home_type) VALUES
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

INSERT INTO floor_plan (floor_plan_id, complex_id, name, beds, baths, rent, description) VALUES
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

INSERT INTO floor_plan_amenity (floor_plan_id, amenity_id) VALUES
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
