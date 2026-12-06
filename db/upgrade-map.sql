-- Adds coordinates for the map to a database set up before it. Keeps everything else.
-- Run once: docker exec -i mysql mysql -uroot -pchange-me hokie_house_swiper < db/upgrade-map.sql

ALTER TABLE complex ADD COLUMN lat DECIMAL(9, 6) NULL, ADD COLUMN lng DECIMAL(9, 6) NULL;

-- Coordinates from OpenStreetMap (Nominatim). Each update only touches the Complex if its name still matches.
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
