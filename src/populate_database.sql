-- Mikkko's and Testimies's password is 4 
INSERT INTO users (username, password_hash) VALUES ('Mikko', 'scrypt:32768:8:1$lFKeWOzQF6RQxpnW$f4b5ecb89730c425c6f68bf41cfc1b29c2888081e7190916df59817f983f7a2cbd68c589775643687d600281d8a9d33cd53f110a52365663f42b69e75059683e');
INSERT INTO users (username, password_hash) VALUES ('Testimies', 'scrypt:32768:8:1$lFKeWOzQF6RQxpnW$f4b5ecb89730c425c6f68bf41cfc1b29c2888081e7190916df59817f983f7a2cbd68c589775643687d600281d8a9d33cd53f110a52365663f42b69e75059683e');

-- MIkko's and Testimies's mons
INSERT INTO mons (mon_name, vimma, sisu, kesto, user_id) VALUES ('SQL-MON', 10, 10, 10, 1);
INSERT INTO mons (mon_name, vimma, sisu, kesto, user_id) VALUES ('Pekka', 20, 15, 100, 1);
INSERT INTO mons (mon_name, vimma, sisu, kesto, user_id) VALUES ('Testiraapale', 1, 1, 1, 1);

INSERT INTO mons (mon_name, vimma, sisu, kesto, user_id) VALUES ('GIGACHAD', 99, 99, 99, 2);
INSERT INTO mons (mon_name, vimma, sisu, kesto, user_id) VALUES ('uivelo', 1, 1, 1, 2);

-- Test comments
INSERT INTO mon_comments (mon_id, user_id, comment) VALUES (1, 2, 'Monisi on ihan surkea');
INSERT INTO mon_comments (mon_id, user_id, comment) VALUES (1, 1, 'EIKÄ OO! APUA APUA ÄITI TESTIMIES KIUSAAAAA~');
INSERT INTO mon_comments (mon_id, user_id, comment) VALUES (1, 2, 'Kevin Was Always Based');

-- Ready stetes for some mons
UPDATE mon_state SET state = 'Ready' WHERE mon_id = 1;
UPDATE mon_state SET state = 'Ready' WHERE mon_id = 3;
UPDATE mon_state SET state = 'Ready' WHERE mon_id = 5;