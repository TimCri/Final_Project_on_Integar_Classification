% Hypothesis space for office_hour(Course, Day, Start, End).
max_vars(4).
max_body(3).
max_clauses(2).

head_pred(office_hour,4).
body_pred(class_start,3).
body_pred(class_end,3).
body_pred(noon,1).
body_pred(one_pm,1).
body_pred(two_pm,1).
body_pred(morning,1).
body_pred(evening,1).
body_pred(one_hour_before,2).
body_pred(two_hours_before,2).

type(office_hour,(course,day,time,time)).
type(class_start,(course,day,time)).
type(class_end,(course,day,time)).
type(noon,(time,)).
type(one_pm,(time,)).
type(two_pm,(time,)).
type(morning,(time,)).
type(evening,(time,)).
type(one_hour_before,(time,time)).
type(two_hours_before,(time,time)).
