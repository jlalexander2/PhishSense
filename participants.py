"""Milestone 8 participant identifiers and enrollment validation.

Identifier helpers and caller-owned transaction enrollment services.
The researcher explicitly supplies the group; no existing accounts are reassigned.
"""
import re
import secrets

RESEARCH_GROUPS = ('experimental', 'control')
GROUP_CAPACITY = 15
PARTICIPANT_USERNAME = re.compile(r'P-[0-9A-F]{12}')


def new_participant_username():
    """Opaque, group-independent pseudonym; persistence must enforce uniqueness.

    This pseudonym is not anonymization or an authentication secret. It does not
    encode identity, study condition, enrollment order or learner performance.
    """
    return 'P-' + secrets.token_hex(6).upper()


def valid_participant_username(value):
    return isinstance(value, str) and PARTICIPANT_USERNAME.fullmatch(value) is not None


def validate_research_group(value):
    if not isinstance(value, str) or value not in RESEARCH_GROUPS:
        raise ValueError('An explicit experimental or control assignment is required.')
    return value


def available_group_slot(occupied_slots):
    """Return a free administrative slot; never chooses a participant's group.

    A future enrollment transaction must reserve this slot under a database
    uniqueness constraint. This calculation alone does not serialize enrollment.
    """
    occupied = set()
    for slot in occupied_slots:
        if type(slot) is not int or not 1 <= slot <= GROUP_CAPACITY:
            raise ValueError('Invalid enrollment slot.')
        occupied.add(slot)
    return next((slot for slot in range(1, GROUP_CAPACITY + 1)
                 if slot not in occupied), None)


def available(conn):
    return conn.execute("""SELECT EXISTS(SELECT 1 FROM information_schema.tables
        WHERE table_schema=current_schema() AND table_name='research_participants') AS present""").fetchone()['present']


def enrollment_for_user(conn,user_id):
    if not available(conn):return None
    return conn.execute('SELECT participant_id,participant_username,study_group FROM research_participants WHERE user_id=%s',
                        (user_id,)).fetchone()


def enroll(conn,group,password):
    """Researcher-only service. Caller owns transaction; new accounts only.

    Slots are serialized across CLI operators with a table lock, then protected
    by database uniqueness constraints. No existing user can be reassigned here.
    """
    from werkzeug.security import generate_password_hash
    from security import MAX_PASSWORD_LENGTH
    group=validate_research_group(group)
    if not isinstance(password,str) or not 12<=len(password)<=MAX_PASSWORD_LENGTH or '\x00' in password:
        raise ValueError('Use a password between 12 and 1024 characters.')
    if not available(conn):raise ValueError('Participant schema is not installed.')
    password_hash=generate_password_hash(password,method='pbkdf2:sha256')
    conn.execute('LOCK TABLE research_participants IN SHARE ROW EXCLUSIVE MODE')
    occupied=[r['group_slot'] for r in conn.execute('SELECT group_slot FROM research_participants WHERE study_group=%s',(group,))]
    slot=available_group_slot(occupied)
    if slot is None:raise ValueError('The selected research group is full.')
    username=new_participant_username()
    # A collision aborts atomically; no automatic assignment retry or group switch.
    email=username.lower()+'@participants.example.invalid'
    uid=conn.execute('INSERT INTO users(username,email,password_hash,study_group) VALUES (%s,%s,%s,%s) RETURNING user_id',
        (username,email,password_hash,group)).fetchone()['user_id']
    row=conn.execute('''INSERT INTO research_participants(user_id,participant_username,study_group,group_slot)
        VALUES (%s,%s,%s,%s) RETURNING participant_id,participant_username,study_group,group_slot''',
        (uid,username,group,slot)).fetchone()
    return dict(row,email=email)
