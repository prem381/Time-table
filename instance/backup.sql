PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE subject (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	total_lectures INTEGER NOT NULL, 
	is_double BOOLEAN, 
	PRIMARY KEY (id)
);
INSERT INTO subject VALUES(1,'Media Skills I (Content Creation for Social Media)',80,1);
INSERT INTO subject VALUES(2,'Ad and Corporate Filmmaking',40,0);
INSERT INTO subject VALUES(3,'Development Communication',60,0);
INSERT INTO subject VALUES(4,'Music Video Production',40,0);
INSERT INTO subject VALUES(5,'Social Media Marketing',52,0);
INSERT INTO subject VALUES(6,'Language and Communication Skills- II',30,0);
INSERT INTO subject VALUES(7,'Specialisation Project',45,0);
INSERT INTO subject VALUES(8,'Media Skills IV (Marketing Campaign)',45,0);
INSERT INTO subject VALUES(9,'Specialisation Project',20,0);
INSERT INTO subject VALUES(10,'Advanced Motion Graphics',35,1);
INSERT INTO subject VALUES(11,'Fundamentals of Advertising',25,0);
INSERT INTO subject VALUES(12,'Video Storytelling',24,0);
INSERT INTO subject VALUES(13,'Audio Storytelling',32,0);
INSERT INTO subject VALUES(14,'Writing for Digital Media',40,0);
INSERT INTO subject VALUES(15,'India and Global Politics',30,0);
INSERT INTO subject VALUES(16,'Communication Theory',25,0);
INSERT INTO subject VALUES(17,'Introduction to Research (P)',32,1);
INSERT INTO subject VALUES(18,'Fundamentals of Cinematography',36,0);
INSERT INTO subject VALUES(19,'Media Skills II (Acting and Performance)',24,1);
INSERT INTO subject VALUES(20,'Media Law and Ethics',28,0);
INSERT INTO subject VALUES(21,'Community Radio Project I',30,0);
INSERT INTO subject VALUES(22,'Film Appreciation',15,0);
INSERT INTO subject VALUES(23,'Employability Skills I',38,0);
INSERT INTO subject VALUES(24,'Social Media Marketing',40,0);
INSERT INTO subject VALUES(26,'Advance Motion Graphic',30,1);
INSERT INTO subject VALUES(27,'Community Radio Project I',30,0);
INSERT INTO subject VALUES(28,'Marketing Management',36,0);
INSERT INTO subject VALUES(29,'Specialisation (P)',15,0);
INSERT INTO subject VALUES(30,'Fundamentals of Marketing',30,0);
CREATE TABLE teacher (
	id INTEGER NOT NULL, 
	name VARCHAR(100), 
	email VARCHAR(100), 
	PRIMARY KEY (id)
);
INSERT INTO teacher VALUES(1,'Ms. Pragya Saini','pragya.saini@bennett.edu.in');
INSERT INTO teacher VALUES(2,'Dr. Anubhav Mathur','anubhav.mathur@bennett.edu.in');
INSERT INTO teacher VALUES(3,'Mr. Ankush','v.akush.kumar@bennett.edu.in');
INSERT INTO teacher VALUES(4,'Dr. Rekha Pachauri','rekha.pachauri@bennett.edu.in');
INSERT INTO teacher VALUES(5,'Dr. Gauri Chakraborty','gauri.chakraborty@bennett.edu.in');
INSERT INTO teacher VALUES(6,'Dr. Moina Khan','moina.khan@bennett.edu.in');
INSERT INTO teacher VALUES(7,'Dr. Sanjay Verma','sanjay.verma@bennett.edu.in');
INSERT INTO teacher VALUES(8,'Dr. Meera Shirodkar','meera.sirordkar@bennett.edu.in');
INSERT INTO teacher VALUES(9,'Dr. Varsha Sisodia','varma.sisodia@bennett.edu.in');
INSERT INTO teacher VALUES(10,'Dr. Pallavi Bansal','pallavi.bansal@bennett.edu.in');
INSERT INTO teacher VALUES(11,'Dr. Tilak Jha','tilak.jha@bennett.edu.in');
INSERT INTO teacher VALUES(12,'Dr. Divya Jha','divya.jha@bennett.edu.in');
INSERT INTO teacher VALUES(13,'Dr. Anvesha Sharma','anvesh.sharma@bennett.edu.in');
INSERT INTO teacher VALUES(14,'Ms. Sneh Gupa','sneh.gupta@bennett.edu.in');
INSERT INTO teacher VALUES(15,'Dr. Vidhanshu Kumar','vidhanshu.kumar@bennett.edu.in');
INSERT INTO teacher VALUES(16,'Mr. Nikhil Pandey','nikhil.pandey@bennett.edu.in');
CREATE TABLE batch (
	id INTEGER NOT NULL, 
	name VARCHAR(100), 
	strength INTEGER, 
	PRIMARY KEY (id)
);
INSERT INTO batch VALUES(1,'BAFTW - Sem III',12);
INSERT INTO batch VALUES(2,'BAFTW Sem-V',15);
INSERT INTO batch VALUES(3,'BAJ&MC Sem V-A',46);
INSERT INTO batch VALUES(4,'BAJ&MC Sem V-B',48);
INSERT INTO batch VALUES(5,'BAMC-Sem III-A',42);
INSERT INTO batch VALUES(6,'BAMC-Sem III-B',46);
INSERT INTO batch VALUES(7,'BAMC-Sem I-A',44);
INSERT INTO batch VALUES(8,'BAMC-Sem I-B',45);
INSERT INTO batch VALUES(9,'BAMC-Sem II-A',44);
INSERT INTO batch VALUES(10,'BAMC-Sem II-B',47);
INSERT INTO batch VALUES(11,'BAFTW-Sem II',14);
INSERT INTO batch VALUES(12,'BAFTW-Sem I',14);
INSERT INTO batch VALUES(13,'BAFTW-Sem IV',12);
CREATE TABLE room (
	id INTEGER NOT NULL, 
	name VARCHAR(50), 
	type VARCHAR(50), 
	capacity INTEGER, 
	PRIMARY KEY (id)
);
INSERT INTO room VALUES(1,'117-GD','Classroom',15);
INSERT INTO room VALUES(2,'314-NLA','Lab',30);
INSERT INTO room VALUES(3,'206-NLA','Lab',30);
INSERT INTO room VALUES(4,'212-NLA','Lab',30);
INSERT INTO room VALUES(5,'304-NCA','Lab',30);
INSERT INTO room VALUES(6,'316-NLA','Lab',30);
INSERT INTO room VALUES(7,'305-NCA','Lab',15);
INSERT INTO room VALUES(8,'204-NCB','Classroom',90);
INSERT INTO room VALUES(9,'118-NTR','Classroom',15);
INSERT INTO room VALUES(10,'005-NCB','Classroom',90);
INSERT INTO room VALUES(11,'204-PCB','Classroom',60);
INSERT INTO room VALUES(12,'109-PCA','Classroom',94);
INSERT INTO room VALUES(13,'310-NCA','Classroom',90);
INSERT INTO room VALUES(14,'317-NCA','Classroom',90);
INSERT INTO room VALUES(15,'121-NGD','Classroom',15);
INSERT INTO room VALUES(16,'111-PTR','Classroom',15);
CREATE TABLE timeslot (
	id INTEGER NOT NULL, 
	slot_number INTEGER, 
	start_time VARCHAR(10), 
	end_time VARCHAR(10), 
	PRIMARY KEY (id)
);
INSERT INTO timeslot VALUES(1,1,'09:30','10:30');
INSERT INTO timeslot VALUES(2,2,'10:35','11:35');
INSERT INTO timeslot VALUES(3,3,'11:40','12:40');
INSERT INTO timeslot VALUES(4,4,'13:45','14:45');
INSERT INTO timeslot VALUES(5,5,'14:50','15:50');
INSERT INTO timeslot VALUES(6,6,'15:55','16:55');
INSERT INTO timeslot VALUES(7,7,'17:00','18:00');
CREATE TABLE holiday (
	id INTEGER NOT NULL, 
	date VARCHAR(20), 
	reason VARCHAR(200), 
	PRIMARY KEY (id)
);
CREATE TABLE teacher_subject (
	teacher_id INTEGER, 
	subject_id INTEGER, 
	FOREIGN KEY(teacher_id) REFERENCES teacher (id), 
	FOREIGN KEY(subject_id) REFERENCES subject (id)
);
INSERT INTO teacher_subject VALUES(1,1);
INSERT INTO teacher_subject VALUES(2,17);
INSERT INTO teacher_subject VALUES(3,19);
INSERT INTO teacher_subject VALUES(4,20);
INSERT INTO teacher_subject VALUES(6,21);
INSERT INTO teacher_subject VALUES(5,22);
INSERT INTO teacher_subject VALUES(3,18);
INSERT INTO teacher_subject VALUES(10,24);
INSERT INTO teacher_subject VALUES(12,1);
INSERT INTO teacher_subject VALUES(11,27);
INSERT INTO teacher_subject VALUES(4,1);
INSERT INTO teacher_subject VALUES(7,23);
INSERT INTO teacher_subject VALUES(8,4);
INSERT INTO teacher_subject VALUES(9,3);
INSERT INTO teacher_subject VALUES(14,28);
INSERT INTO teacher_subject VALUES(15,29);
INSERT INTO teacher_subject VALUES(5,7);
INSERT INTO teacher_subject VALUES(16,2);
INSERT INTO teacher_subject VALUES(13,30);
CREATE TABLE batch_subject (
	id INTEGER NOT NULL, 
	batch_id INTEGER, 
	subject_id INTEGER, 
	is_double BOOLEAN, 
	lectures_required INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(batch_id) REFERENCES batch (id), 
	FOREIGN KEY(subject_id) REFERENCES subject (id)
);
INSERT INTO batch_subject VALUES(1,7,11,0,0);
INSERT INTO batch_subject VALUES(2,8,11,0,0);
INSERT INTO batch_subject VALUES(3,1,1,1,0);
INSERT INTO batch_subject VALUES(4,1,18,0,0);
INSERT INTO batch_subject VALUES(5,1,20,0,0);
INSERT INTO batch_subject VALUES(6,1,27,0,0);
INSERT INTO batch_subject VALUES(7,1,22,0,0);
INSERT INTO batch_subject VALUES(8,1,19,0,0);
INSERT INTO batch_subject VALUES(9,1,17,0,0);
INSERT INTO batch_subject VALUES(10,2,2,0,0);
INSERT INTO batch_subject VALUES(11,2,6,0,0);
INSERT INTO batch_subject VALUES(12,2,3,0,0);
INSERT INTO batch_subject VALUES(13,2,10,1,0);
INSERT INTO batch_subject VALUES(14,2,5,0,0);
INSERT INTO batch_subject VALUES(15,2,4,0,0);
INSERT INTO batch_subject VALUES(16,2,10,0,0);
INSERT INTO batch_subject VALUES(17,3,3,0,0);
INSERT INTO batch_subject VALUES(18,3,6,0,0);
INSERT INTO batch_subject VALUES(19,3,5,0,0);
INSERT INTO batch_subject VALUES(20,3,29,1,0);
CREATE TABLE timetable (
	id INTEGER NOT NULL, 
	day VARCHAR(20), 
	timeslot_id INTEGER, 
	batch_id INTEGER, 
	subject_id INTEGER, 
	teacher_id INTEGER, 
	room_id INTEGER, 
	is_cancelled BOOLEAN, 
	PRIMARY KEY (id), 
	FOREIGN KEY(timeslot_id) REFERENCES timeslot (id), 
	FOREIGN KEY(batch_id) REFERENCES batch (id), 
	FOREIGN KEY(subject_id) REFERENCES subject (id), 
	FOREIGN KEY(teacher_id) REFERENCES teacher (id), 
	FOREIGN KEY(room_id) REFERENCES room (id)
);
INSERT INTO timetable VALUES(1,'Monday',1,1,1,4,11,0);
INSERT INTO timetable VALUES(2,'Monday',2,1,1,4,11,0);
INSERT INTO timetable VALUES(3,'Monday',3,1,27,11,4,0);
INSERT INTO timetable VALUES(4,'Monday',4,1,19,3,8,0);
INSERT INTO timetable VALUES(5,'Monday',5,1,27,11,4,0);
INSERT INTO timetable VALUES(6,'Monday',6,1,18,3,5,0);
INSERT INTO timetable VALUES(7,'Monday',7,1,27,11,3,0);
INSERT INTO timetable VALUES(8,'Tuesday',1,1,17,2,3,0);
INSERT INTO timetable VALUES(9,'Tuesday',2,1,19,3,15,0);
INSERT INTO timetable VALUES(10,'Tuesday',3,1,1,4,3,0);
INSERT INTO timetable VALUES(11,'Tuesday',4,1,1,4,3,0);
INSERT INTO timetable VALUES(12,'Tuesday',5,1,17,2,14,0);
INSERT INTO timetable VALUES(13,'Tuesday',6,1,17,2,1,0);
INSERT INTO timetable VALUES(14,'Tuesday',7,1,20,4,3,0);
INSERT INTO timetable VALUES(15,'Wednesday',1,1,17,2,12,0);
INSERT INTO timetable VALUES(16,'Wednesday',2,1,20,4,5,0);
INSERT INTO timetable VALUES(17,'Wednesday',3,1,19,3,11,0);
INSERT INTO timetable VALUES(18,'Wednesday',4,1,20,4,12,0);
INSERT INTO timetable VALUES(19,'Wednesday',5,1,27,11,10,0);
INSERT INTO timetable VALUES(20,'Wednesday',6,1,27,11,12,0);
INSERT INTO timetable VALUES(21,'Wednesday',7,1,17,2,9,0);
INSERT INTO timetable VALUES(22,'Thursday',1,1,27,11,8,0);
INSERT INTO timetable VALUES(23,'Thursday',2,1,22,5,9,0);
INSERT INTO timetable VALUES(24,'Thursday',3,1,22,5,4,0);
INSERT INTO timetable VALUES(25,'Thursday',4,1,17,2,2,0);
INSERT INTO timetable VALUES(26,'Thursday',5,1,18,3,14,0);
INSERT INTO timetable VALUES(27,'Thursday',6,1,1,1,7,0);
INSERT INTO timetable VALUES(28,'Thursday',7,1,1,1,7,0);
INSERT INTO timetable VALUES(29,'Friday',1,1,20,4,10,0);
INSERT INTO timetable VALUES(30,'Friday',2,1,20,4,4,0);
INSERT INTO timetable VALUES(31,'Friday',3,1,22,5,11,0);
INSERT INTO timetable VALUES(32,'Friday',4,1,20,4,3,0);
INSERT INTO timetable VALUES(33,'Friday',5,1,18,3,3,0);
INSERT INTO timetable VALUES(34,'Friday',6,1,20,4,8,0);
INSERT INTO timetable VALUES(35,'Friday',7,1,19,3,2,0);
INSERT INTO timetable VALUES(36,'Monday',1,2,3,9,12,0);
INSERT INTO timetable VALUES(37,'Monday',4,2,4,8,10,0);
INSERT INTO timetable VALUES(38,'Monday',5,2,2,16,5,0);
INSERT INTO timetable VALUES(39,'Tuesday',2,2,3,9,6,0);
INSERT INTO timetable VALUES(40,'Tuesday',3,2,3,9,9,0);
INSERT INTO timetable VALUES(41,'Tuesday',6,2,4,8,16,0);
INSERT INTO timetable VALUES(42,'Tuesday',7,2,4,8,15,0);
INSERT INTO timetable VALUES(43,'Wednesday',3,2,4,8,10,0);
INSERT INTO timetable VALUES(44,'Wednesday',6,2,2,16,4,0);
INSERT INTO timetable VALUES(45,'Friday',1,2,3,9,15,0);
INSERT INTO timetable VALUES(46,'Friday',2,2,3,9,8,0);
INSERT INTO timetable VALUES(47,'Friday',5,2,3,9,16,0);
INSERT INTO timetable VALUES(48,'Friday',6,2,3,9,11,0);
INSERT INTO timetable VALUES(49,'Friday',7,2,3,9,7,0);
INSERT INTO timetable VALUES(50,'Monday',2,3,3,9,12,0);
INSERT INTO timetable VALUES(51,'Monday',3,3,3,9,10,0);
INSERT INTO timetable VALUES(52,'Monday',5,3,29,15,7,0);
INSERT INTO timetable VALUES(53,'Monday',6,3,29,15,7,0);
INSERT INTO timetable VALUES(54,'Monday',7,3,3,9,16,0);
INSERT INTO timetable VALUES(55,'Tuesday',7,3,3,9,16,0);
INSERT INTO timetable VALUES(56,'Wednesday',1,3,29,15,7,0);
INSERT INTO timetable VALUES(57,'Wednesday',2,3,29,15,7,0);
INSERT INTO timetable VALUES(58,'Wednesday',3,3,29,15,1,0);
INSERT INTO timetable VALUES(59,'Wednesday',4,3,29,15,1,0);
INSERT INTO timetable VALUES(60,'Wednesday',6,3,3,9,11,0);
INSERT INTO timetable VALUES(61,'Wednesday',7,3,3,9,8,0);
INSERT INTO timetable VALUES(62,'Thursday',3,3,3,9,16,0);
INSERT INTO timetable VALUES(63,'Thursday',6,3,29,15,10,0);
INSERT INTO timetable VALUES(64,'Thursday',7,3,29,15,10,0);
COMMIT;
