% Learned by Popper from the professor's office hours. Not written by hand.
% office_hour(Course, Day, Start, End)
office_hour(A,B,C,D) :- evening(D), class_start(A,B,D), two_hours_before(C,D).
office_hour(A,B,C,D) :- class_end(A,B,C), one_pm(D), morning(C).
