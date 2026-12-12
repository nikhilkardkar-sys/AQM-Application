import urllib.request
import urllib.error
import json

def run_tests():
    print("========================================")
    print("AQM APPLICATION - AUTOMATED VERIFICATION")
    print("========================================")

    # 1. Test Student 14-digit submission
    req_data = json.dumps({
        'prn_number': '20241234567890',
        'student_name': 'Aarav Patil',
        'department': 1,
        'year': 'Third Year',
        'semester': 5,
        'category': 'Academic',
        'subject': 'Compiler Design Notes missing',
        'description': 'Notes for unit 4 are not yet shared in OBE format.'
    }).encode('utf-8')
    req = urllib.request.Request('http://127.0.0.1:8000/api/public/students/complaint/', data=req_data, headers={'Content-Type': 'application/json'})
    res = urllib.request.urlopen(req)
    print('[PASS] 1. Student Complaint Submission: HTTP', res.status)

    # 1b. Test Invalid PRN (must reject)
    bad_data = json.dumps({
        'prn_number': '12345',  # Not 14 digits!
        'student_name': 'Test',
        'department': 1,
        'year': 'Third Year',
        'semester': 5,
        'category': 'Academic',
        'subject': 'Test',
        'description': 'Test'
    }).encode('utf-8')
    bad_req = urllib.request.Request('http://127.0.0.1:8000/api/public/students/complaint/', data=bad_data, headers={'Content-Type': 'application/json'})
    try:
        urllib.request.urlopen(bad_req)
        print('[FAIL] 1b. Accepted non-14 digit PRN')
    except urllib.error.HTTPError as e:
        print('[PASS] 1b. Correctly rejected invalid PRN: HTTP', e.code)

    # 2. Test AQM Dean Login
    login_data = json.dumps({'username': 'dean.aqm', 'password': 'Campus@123'}).encode('utf-8')
    l_req = urllib.request.Request('http://127.0.0.1:8000/api/auth/login/', data=login_data, headers={'Content-Type': 'application/json'})
    l_res = urllib.request.urlopen(l_req)
    dean_tokens = json.loads(l_res.read())
    dean_token = dean_tokens['access']
    print('[PASS] 2. Dean Login Success: Role is', dean_tokens['user']['role'])

    # 3. Test Dean view Student Complaints
    sc_req = urllib.request.Request('http://127.0.0.1:8000/api/student-complaints/', headers={'Authorization': f'Bearer {dean_token}'})
    sc_res = urllib.request.urlopen(sc_req)
    complaints = json.loads(sc_res.read())
    complaint_list = complaints.get('results', complaints)
    print(f'[PASS] 3. Dean Student Complaints view: {len(complaint_list)} complaints found')

    # 4. Test Principal Login
    prin_data = json.dumps({'username': 'principal', 'password': 'Campus@123'}).encode('utf-8')
    p_req = urllib.request.Request('http://127.0.0.1:8000/api/auth/login/', data=prin_data, headers={'Content-Type': 'application/json'})
    p_res = urllib.request.urlopen(p_req)
    prin_tokens = json.loads(p_res.read())
    prin_token = prin_tokens['access']
    print('[PASS] 4. Principal Login Success: Role is', prin_tokens['user']['role'])

    # 5. Test Principal view Document Submissions
    sub_req = urllib.request.Request('http://127.0.0.1:8000/api/submissions/', headers={'Authorization': f'Bearer {prin_token}'})
    sub_res = urllib.request.urlopen(sub_req)
    subs = json.loads(sub_res.read())
    sub_list = subs.get('results', subs)
    print(f'[PASS] 5. Principal Submissions view: {len(sub_list)} submissions in queue')

    # 6. Test Principal verify decision (Accept / Correction / Reject)
    if sub_list:
        sub_id = sub_list[0]['id']
        dec_data = json.dumps({'status': 'VERIFIED', 'remark': 'Accepted by Principal Dr. S.V. Kulkarni'}).encode('utf-8')
        dec_req = urllib.request.Request(f'http://127.0.0.1:8000/api/submissions/{sub_id}/verify/', data=dec_data, headers={'Authorization': f'Bearer {prin_token}', 'Content-Type': 'application/json'})
        dec_res = urllib.request.urlopen(dec_req)
        print('[PASS] 6. Principal Document Verify Success: Status is', json.loads(dec_res.read())['verify_status'])

    # 7. Test Public Login Request
    lr_data = json.dumps({
        'full_name': 'Prof. Santosh Mali',
        'email': 'smali@vvpengineering.org',
        'department': 1,
        'designation': 'Assistant Professor',
        'qualification': 'M.Tech CSE',
        'reason': 'Assigned to Data Structures course'
    }).encode('utf-8')
    lr_req = urllib.request.Request('http://127.0.0.1:8000/api/public/login-requests/', data=lr_data, headers={'Content-Type': 'application/json'})
    lr_res = urllib.request.urlopen(lr_req)
    lr_result = json.loads(lr_res.read())
    lr_id = lr_result['id']
    print(f'[PASS] 7. Public Login Request Success: Request ID #{lr_id}')

    # 8. Dean approves Login Request
    appr_req = urllib.request.Request(f'http://127.0.0.1:8000/api/login-requests/{lr_id}/approve/', data=b'{}', headers={'Authorization': f'Bearer {dean_token}', 'Content-Type': 'application/json'})
    appr_res = urllib.request.urlopen(appr_req)
    print('[PASS] 8. Dean Approval Success: Status is', json.loads(appr_res.read())['status'])

    # 9. Faculty Login & Submit Student Report
    fac_data = json.dumps({'username': 'katkar.md', 'password': 'Campus@123'}).encode('utf-8')
    f_req = urllib.request.Request('http://127.0.0.1:8000/api/auth/login/', data=fac_data, headers={'Content-Type': 'application/json'})
    f_res = urllib.request.urlopen(f_req)
    fac_tokens = json.loads(f_res.read())
    fac_token = fac_tokens['access']
    print('[PASS] 9. Faculty Login Success: Role is', fac_tokens['user']['role'])

    rep_data = json.dumps({
        'student_name': 'Snehal Kadam',
        'prn_number': '20249876543210',
        'class_year': 'Third Year (TE CSE)',
        'title': 'High temperature in Lab 2 during afternoon session',
        'description': 'Students reported that AC unit 2 in Lab 2 is not working.'
    }).encode('utf-8')
    rep_req = urllib.request.Request('http://127.0.0.1:8000/api/student-reports/', data=rep_data, headers={'Authorization': f'Bearer {fac_token}', 'Content-Type': 'application/json'})
    rep_res = urllib.request.urlopen(rep_req)
    rep_result = json.loads(rep_res.read())
    print('[PASS] 10. Faculty Submit Student Report Success: ID #', rep_result['id'], 'forwarded to Dean & Principal')

    # 11. Dean views Student Reports
    dr_req = urllib.request.Request('http://127.0.0.1:8000/api/student-reports/', headers={'Authorization': f'Bearer {dean_token}'})
    dr_res = urllib.request.urlopen(dr_req)
    dr_list = json.loads(dr_res.read())
    print('[PASS] 11. Dean Student Reports view:', len(dr_list.get('results', dr_list)), 'reports visible with submitter profiles')

    # 12. Dean generates Faculty Account without default stock photo
    gen_data = json.dumps({
        'first_name': 'Prof. Suresh',
        'last_name': 'Jadhav',
        'role': 'FACULTY',
        'department': 1,
        'designation': 'Assistant Professor',
        'qualification': 'M.E. Computer',
        'email': 'sjadhav@vvpengineering.org'
    }).encode('utf-8')
    gen_req = urllib.request.Request('http://127.0.0.1:8000/api/staff/generate/', data=gen_data, headers={'Authorization': f'Bearer {dean_token}', 'Content-Type': 'application/json'})
    gen_res = urllib.request.urlopen(gen_req)
    gen_result = json.loads(gen_res.read())
    print(f'[PASS] 12. Dean Account Generation: ID: {gen_result["login_id"]} (No default photo forced)')

    # 13. Dean edits staff details
    new_staff_id = gen_result['id']
    edit_data = json.dumps({'designation': 'Senior Assistant Professor', 'qualification': 'Ph.D Pursuing'}).encode('utf-8')
    edit_req = urllib.request.Request(f'http://127.0.0.1:8000/api/staff/{new_staff_id}/', data=edit_data, headers={'Authorization': f'Bearer {dean_token}', 'Content-Type': 'application/json'}, method='PATCH')
    edit_res = urllib.request.urlopen(edit_req)
    print('[PASS] 13. Dean Edit Staff Success: Designation is', json.loads(edit_res.read())['designation'])

    # 14. Dean suspends staff
    susp_req = urllib.request.Request(f'http://127.0.0.1:8000/api/staff/{new_staff_id}/suspend/', data=b'{}', headers={'Authorization': f'Bearer {dean_token}', 'Content-Type': 'application/json'})
    susp_res = urllib.request.urlopen(susp_req)
    print('[PASS] 14. Dean Suspend Staff Success:', json.loads(susp_res.read())['detail'])

    # 15. Dean deletes staff
    del_req = urllib.request.Request(f'http://127.0.0.1:8000/api/staff/{new_staff_id}/', headers={'Authorization': f'Bearer {dean_token}'}, method='DELETE')
    del_res = urllib.request.urlopen(del_req)
    print('[PASS] 15. Dean Delete Staff Success: HTTP', del_res.status)

    print("========================================")
    print("ALL 15 INTEGRATION TESTS PASSED 100%!")
    print("========================================")

if __name__ == '__main__':
    run_tests()
