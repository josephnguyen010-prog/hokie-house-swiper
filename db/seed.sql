-- Hokie Food Swiper demo data. Load after schema.sql.
-- Locations are real Virginia Tech dining venues and downtown Blacksburg restaurants.
-- Dishes are typical of each place (campus venue named where known); prices are
-- approximate and Tags are illustrative. Always confirm allergens with the restaurant.

USE hokie_food_swiper;

INSERT INTO location (location_id, name, area) VALUES
    (1, 'D2 at Dietrick',     'On campus'),
    (2, 'Owens Food Court',   'On campus'),
    (3, 'Turner Place',       'On campus'),
    (4, 'Squires Food Court', 'On campus'),
    (5, 'Cabo Fish Taco',     'Downtown'),
    (6, 'Gillie''s',          'Downtown'),
    (7, 'Mellow Mushroom',    'Downtown'),
    (8, 'The Burg',           'Downtown');

INSERT INTO tag (tag_id, name) VALUES
    (1, 'Vegetarian'),
    (2, 'Vegan'),
    (3, 'Gluten-free'),
    (4, 'Halal');

INSERT INTO dish (dish_id, location_id, name, price, description) VALUES
    -- D2: all-you-care-to-eat stations
    (1,  1, 'Chicken Tikka Masala Bowl',  9.25, 'Spiced tomato-cream chicken over basmati rice. Contains dairy.'),
    (2,  1, 'Margherita Flatbread',       7.50, 'Tomato, fresh mozzarella and basil. Contains wheat and dairy.'),
    (3,  1, 'Build-Your-Own Stir Fry',    8.75, 'Choose your protein and vegetables, cooked to order. Sauces contain soy.'),
    (4,  1, 'Black Bean Burger',          7.95, 'Plant-based black bean patty on a vegan bun.'),
    (5,  1, 'Soft-Serve Sundae',          3.50, 'Vanilla soft-serve with your choice of toppings. Contains dairy.'),
    -- Owens Food Court: Pops and Franks, Globowl Kitchen, Farms
    (6,  2, 'Cheeseburger',               6.95, 'Pops and Franks grill: quarter-pound burger with American cheese.'),
    (7,  2, 'Falafel Bowl',               7.25, 'Globowl Kitchen: falafel, hummus, rice and pickled vegetables. Contains sesame.'),
    (8,  2, 'Turkey Club Sandwich',       7.95, 'Pops and Franks deli: turkey, bacon, lettuce and tomato on toast.'),
    (9,  2, 'Farms Harvest Salad',        6.50, 'Greens, chickpeas, cucumber and lemon vinaigrette.'),
    (10, 2, 'Beef Pho',                   9.50, 'Globowl Kitchen: rice noodles in slow-simmered beef broth.'),
    -- Turner Place: Qdoba, Bruegger's, Origami, 1872 Fire Grill
    (11, 3, 'Qdoba Chicken Burrito Bowl', 9.75, 'Rice, black beans, grilled chicken, salsa and corn.'),
    (12, 3, 'Bruegger''s Everything Bagel', 3.25, 'Toasted everything bagel with cream cheese. Contains wheat, dairy and sesame.'),
    (13, 3, 'Origami Hibachi Chicken',   11.95, 'Grilled chicken with fried rice and vegetables. Contains soy and egg.'),
    (14, 3, 'Origami Avocado Roll',       7.50, 'Avocado and cucumber sushi roll.'),
    (15, 3, '1872 Fire Grill Ribeye',    16.95, 'Grilled ribeye steak with roasted potatoes.'),
    -- Squires Food Court: Burger 37
    (16, 4, 'Burger 37 Classic',          8.50, 'Burger with lettuce, tomato and house sauce. Contains wheat and egg.'),
    (17, 4, 'Burger 37 Veggie Burger',    8.25, 'Veggie patty with lettuce and tomato. Contains wheat and dairy.'),
    (18, 4, 'Seasoned Fries',             3.25, 'Crispy seasoned fries.'),
    (19, 4, 'Cheeseburger',               9.25, 'Burger 37 cheeseburger with cheddar on a brioche bun.'),
    (20, 4, 'Chicken Shawarma Wrap',      8.95, 'Spiced chicken, garlic sauce and pickles in a wrap.'),
    -- Cabo Fish Taco
    (21, 5, 'Fish Tacos',                11.95, 'Two grilled fish tacos on corn tortillas with slaw.'),
    (22, 5, 'Shrimp Tacos',              12.95, 'Two shrimp tacos with chipotle slaw. Contains shellfish.'),
    (23, 5, 'Veggie Burrito',            10.50, 'Rice, beans, peppers and cheese. Contains wheat and dairy.'),
    (24, 5, 'Chips and Queso',            6.95, 'Corn chips with warm queso. Contains dairy.'),
    (25, 5, 'Chicken Quesadilla',        10.95, 'Grilled chicken and cheese in a flour tortilla.'),
    -- Gillie's: vegetarian and vegan
    (26, 6, 'Tofu Scramble',             10.95, 'Scrambled tofu with vegetables and potatoes. Contains soy.'),
    (27, 6, 'Buckwheat Pancakes',         9.50, 'A short stack with maple syrup. Contains egg and dairy.'),
    (28, 6, 'Lentil Curry',              12.50, 'Red lentils in coconut curry over rice.'),
    (29, 6, 'Huevos Rancheros',          11.25, 'Eggs, black beans and salsa on corn tortillas.'),
    (30, 6, 'Black Bean Chili',           8.95, 'A big bowl of three-bean chili.'),
    -- Mellow Mushroom
    (31, 7, 'Holy Shiitake Pizza',       15.49, 'Shiitake, button and portobello mushrooms with garlic aioli. Contains wheat, dairy and egg.'),
    (32, 7, 'Pepperoni Pizza',           13.99, 'Classic pepperoni with mozzarella. Contains wheat and dairy.'),
    (33, 7, 'Kosmic Karma Pizza',        14.99, 'Spinach, feta, sun-dried tomatoes and a pesto swirl. Contains wheat and dairy.'),
    (34, 7, 'Pretzel Bites',              8.49, 'Soft pretzel bites with beer cheese. Contains wheat and dairy.'),
    (35, 7, 'Vegan Veggie Pizza',        14.49, 'Dairy-free cheese with peppers, onions and mushrooms. Contains wheat.'),
    -- The Burg: Latino kitchen
    (36, 8, 'Chicken Tacos',             11.00, 'Three chicken tacos on corn tortillas with salsa verde.'),
    (37, 8, 'Milanesa Napolitana',       16.00, 'Breaded cutlet topped with ham, tomato sauce and cheese. Contains wheat and dairy.'),
    (38, 8, 'Chocoflan',                  7.00, 'Chocolate cake layered with flan. Contains egg, dairy and wheat.'),
    (39, 8, 'Beef Empanadas',             9.00, 'Two baked beef empanadas. Contains wheat.'),
    (40, 8, 'Elote',                      6.00, 'Grilled corn with cotija, lime and chili. Contains dairy.');

-- 1 Vegetarian, 2 Vegan, 3 Gluten-free, 4 Halal
INSERT INTO dish_tag (dish_id, tag_id) VALUES
    (1, 3), (1, 4),
    (2, 1),
    (4, 1), (4, 2),
    (5, 1), (5, 3),
    (7, 1), (7, 2), (7, 4),
    (9, 1), (9, 2), (9, 3),
    (10, 3),
    (11, 3),
    (12, 1),
    (14, 1), (14, 2), (14, 3),
    (15, 3),
    (17, 1),
    (18, 1), (18, 2), (18, 3),
    (20, 4),
    (21, 3),
    (22, 3),
    (23, 1),
    (24, 1), (24, 3),
    (26, 1), (26, 2), (26, 3),
    (27, 1),
    (28, 1), (28, 2), (28, 3),
    (29, 1), (29, 3),
    (30, 1), (30, 2), (30, 3),
    (31, 1),
    (33, 1),
    (34, 1),
    (35, 1), (35, 2),
    (36, 3),
    (38, 1),
    (40, 1), (40, 3);

INSERT INTO student (student_id, display_name) VALUES
    (1, 'Alex'),
    (2, 'Jordan'),
    (3, 'Sam');

INSERT INTO swipe (student_id, dish_id, verdict) VALUES
    -- Alex: likes D2 most, then Cabo
    (1, 1, 'Like'), (1, 4, 'Like'), (1, 5, 'Like'),
    (1, 21, 'Like'), (1, 24, 'Like'),
    (1, 7, 'Like'),
    (1, 6, 'Pass'), (1, 16, 'Pass'), (1, 37, 'Pass'),
    -- Jordan: likes The Burg and Mellow Mushroom
    (2, 36, 'Like'), (2, 37, 'Like'), (2, 39, 'Like'),
    (2, 32, 'Like'), (2, 34, 'Like'),
    (2, 8, 'Like'),
    (2, 26, 'Pass'), (2, 28, 'Pass'), (2, 14, 'Pass'),
    -- Sam: plant-based, mostly Gillie's
    (3, 26, 'Like'), (3, 28, 'Like'), (3, 30, 'Like'),
    (3, 14, 'Like'), (3, 9, 'Like'), (3, 35, 'Like'),
    (3, 21, 'Pass'), (3, 36, 'Pass'), (3, 6, 'Pass');
