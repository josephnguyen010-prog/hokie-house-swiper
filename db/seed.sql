-- Hokie Food Swiper demo data. Load after schema.sql.
-- Location names are real Blacksburg places; Dish names, prices and
-- descriptions are illustrative demo data, not copied from real menus.

USE hokie_food_swiper;

INSERT INTO location (location_id, name, area) VALUES
    (1, 'D2 at Dietrick',        'On campus'),
    (2, 'Owens Food Court',      'On campus'),
    (3, 'Turner Place',          'On campus'),
    (4, 'West End Market',       'On campus'),
    (5, 'Benny Marzano''s',      'Downtown'),
    (6, 'Cabo Fish Taco',        'Downtown'),
    (7, 'Gillie''s',             'Downtown'),
    (8, 'Sharkey''s',            'Downtown');

INSERT INTO tag (tag_id, name) VALUES
    (1, 'Vegetarian'),
    (2, 'Vegan'),
    (3, 'Gluten-free'),
    (4, 'Halal');

INSERT INTO dish (dish_id, location_id, name, price, description) VALUES
    (1,  1, 'Chicken Tikka Masala Bowl', 9.25,  'Spiced tomato-cream chicken over basmati rice.'),
    (2,  1, 'Margherita Flatbread',      7.50,  'Tomato, fresh mozzarella and basil.'),
    (3,  1, 'Build-Your-Own Stir Fry',   8.75,  'Pick your protein and veggies, cooked to order.'),
    (4,  1, 'Black Bean Burger',         7.95,  'Plant-based patty on a vegan bun.'),
    (5,  1, 'Soft-Serve Sundae',         3.50,  'Vanilla soft-serve with your choice of toppings.'),
    (6,  2, 'Cheeseburger',              6.95,  'Quarter-pound burger with American cheese.'),
    (7,  2, 'Falafel Wrap',              7.25,  'Falafel, hummus and pickled veggies in a wrap.'),
    (8,  2, 'Chicken Tenders and Fries', 7.95,  'Four crispy tenders with seasoned fries.'),
    (9,  2, 'Garden Salad Bowl',         6.50,  'Greens, chickpeas, cucumber and lemon vinaigrette.'),
    (10, 2, 'Beef Pho',                  9.50,  'Rice noodles in slow-simmered beef broth.'),
    (11, 3, 'Burrito Bowl',              9.75,  'Rice, beans, grilled chicken, salsa and corn.'),
    (12, 3, 'Bagel with Cream Cheese',   3.25,  'Toasted everything bagel.'),
    (13, 3, 'Halal Chicken over Rice',   9.95,  'Halal chicken with yellow rice and white sauce.'),
    (14, 3, 'Tofu Poke Bowl',           10.25,  'Marinated tofu, rice, edamame and seaweed salad.'),
    (15, 3, 'Pepperoni Pizza Slice',     3.95,  'Classic New York-style slice.'),
    (16, 4, 'Prime Rib Sandwich',       12.50,  'Shaved prime rib with au jus.'),
    (17, 4, 'Grilled Salmon Plate',     13.95,  'Salmon fillet with roasted vegetables.'),
    (18, 4, 'Mushroom Risotto',         10.50,  'Creamy arborio rice with wild mushrooms.'),
    (19, 4, 'Cheeseburger',              9.25,  'Half-pound burger with cheddar on brioche.'),
    (20, 4, 'Chocolate Lava Cake',       5.25,  'Warm cake with a molten center.'),
    (21, 5, 'Cheese Pizza Slice',        4.50,  'A giant slice of cheese pizza.'),
    (22, 5, 'Pepperoni Pizza Slice',     4.95,  'A giant slice with pepperoni.'),
    (23, 5, 'Buffalo Chicken Slice',     5.25,  'Buffalo chicken and ranch on a giant slice.'),
    (24, 5, 'Garlic Knots',              4.00,  'Six knots with marinara.'),
    (25, 5, 'Vegan Cheese Slice',        5.50,  'A giant slice with dairy-free cheese.'),
    (26, 6, 'Fish Tacos',               11.95,  'Two grilled fish tacos on corn tortillas.'),
    (27, 6, 'Shrimp Tacos',             12.95,  'Two shrimp tacos with chipotle slaw.'),
    (28, 6, 'Veggie Burrito',           10.50,  'Rice, beans, peppers and cheese.'),
    (29, 6, 'Chips and Queso',           6.95,  'Corn chips with warm queso.'),
    (30, 6, 'Chicken Quesadilla',       10.95,  'Grilled chicken and cheese in a flour tortilla.'),
    (31, 7, 'Tofu Scramble',            10.95,  'Scrambled tofu with vegetables and potatoes.'),
    (32, 7, 'Buckwheat Pancakes',        9.50,  'A short stack with maple syrup.'),
    (33, 7, 'Lentil Curry',             12.50,  'Red lentils in coconut curry over rice.'),
    (34, 7, 'Huevos Rancheros',         11.25,  'Eggs, black beans and salsa on corn tortillas.'),
    (35, 7, 'Black Bean Chili',          8.95,  'A big bowl of three-bean chili.'),
    (36, 8, 'Buffalo Wings',            12.99,  'Ten wings in buffalo sauce.'),
    (37, 8, 'Baby Back Ribs',           18.99,  'A half rack with barbecue sauce.'),
    (38, 8, 'Fried Pickles',             7.49,  'Battered pickle chips with ranch.'),
    (39, 8, 'Pulled Pork Sandwich',     11.49,  'Smoked pulled pork with slaw.'),
    (40, 8, 'Loaded Tots',               8.99,  'Tater tots with cheese and scallions.');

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
    (13, 3), (13, 4),
    (14, 1), (14, 2), (14, 3),
    (17, 3),
    (18, 1), (18, 3),
    (20, 1),
    (21, 1),
    (24, 1),
    (25, 1), (25, 2),
    (26, 3),
    (27, 3),
    (28, 1),
    (29, 1), (29, 3),
    (31, 1), (31, 2), (31, 3),
    (32, 1),
    (33, 1), (33, 2), (33, 3),
    (34, 1), (34, 3),
    (35, 1), (35, 2), (35, 3),
    (36, 3),
    (37, 3),
    (38, 1),
    (40, 1);

INSERT INTO student (student_id, display_name) VALUES
    (1, 'Alex'),
    (2, 'Jordan'),
    (3, 'Sam');

INSERT INTO swipe (student_id, dish_id, verdict) VALUES
    -- Alex: likes D2 most, then Cabo
    (1, 1, 'Like'), (1, 4, 'Like'), (1, 5, 'Like'),
    (1, 26, 'Like'), (1, 29, 'Like'),
    (1, 7, 'Like'),
    (1, 6, 'Pass'), (1, 16, 'Pass'), (1, 37, 'Pass'),
    -- Jordan: likes Sharkey's and Benny's
    (2, 36, 'Like'), (2, 37, 'Like'), (2, 39, 'Like'),
    (2, 22, 'Like'), (2, 23, 'Like'),
    (2, 8, 'Like'),
    (2, 31, 'Pass'), (2, 33, 'Pass'), (2, 14, 'Pass'),
    -- Sam: plant-based, mostly Gillie's
    (3, 31, 'Like'), (3, 33, 'Like'), (3, 35, 'Like'),
    (3, 14, 'Like'), (3, 9, 'Like'), (3, 25, 'Like'),
    (3, 26, 'Pass'), (3, 36, 'Pass'), (3, 6, 'Pass');
