# Original Order Management System - contains code smells intentionally

import datetime

# Global variables (bad practice)
orders = []
c = 0  # counter

def add(n, p, q, e):
    global c
    c = c + 1
    o = {}
    o['id'] = c
    o['name'] = n
    o['price'] = p
    o['quantity'] = q
    o['email'] = e
    o['status'] = 'pending'
    o['date'] = datetime.datetime.now()
    orders.append(o)
    return o['id']

def calc(o):
    # Long method doing too many things
    total = 0
    if o['quantity'] > 0:
        total = o['price'] * o['quantity']
    else:
        total = 0
    disc = 0
    if total > 1000:
        if total > 5000:
            disc = total * 0.15
        else:
            disc = total * 0.10
    else:
        if total > 500:
            disc = total * 0.05
        else:
            disc = 0
    tax = 0
    if o['status'] == 'pending':
        tax = total * 0.20
    elif o['status'] == 'confirmed':
        tax = total * 0.20
    elif o['status'] == 'shipped':
        tax = total * 0.20
    elif o['status'] == 'delivered':
        tax = total * 0.20
    elif o['status'] == 'cancelled':
        tax = 0
    else:
        tax = total * 0.20
    final = total - disc + tax
    return final

def get_order(id):
    result = None
    for i in range(len(orders)):
        if orders[i]['id'] == id:
            result = orders[i]
    return result

def upd_status(id, s):
    # Magic strings scattered everywhere
    for i in range(len(orders)):
        if orders[i]['id'] == id:
            if s == 'pending' or s == 'confirmed' or s == 'shipped' or s == 'delivered' or s == 'cancelled':
                orders[i]['status'] = s
                return True
            else:
                return False
    return False

def print_ord(id):
    # Method doing too many things, poor naming
    o = None
    for i in range(len(orders)):
        if orders[i]['id'] == id:
            o = orders[i]
    if o == None:
        print("not found")
        return
    print("============================")
    print("Order ID: " + str(o['id']))
    print("Customer: " + o['name'])
    print("Email: " + o['email'])
    print("Product Price: " + str(o['price']))
    print("Quantity: " + str(o['quantity']))
    print("Status: " + o['status'])
    t = calc(o)
    print("Total: " + str(t))
    print("============================")

def get_by_status(s):
    result = []
    for i in range(len(orders)):
        if orders[i]['status'] == s:
            result.append(orders[i])
    return result

def del_order(id):
    for i in range(len(orders)):
        if orders[i]['id'] == id:
            orders.pop(i)
            return True
    return False

def val(n, p, q, e):
    # Long validation method with deeply nested conditions
    ok = True
    msg = ""
    if n == None or n == "":
        ok = False
        msg = "name required"
    else:
        if len(n) < 2:
            ok = False
            msg = "name too short"
        else:
            if len(n) > 100:
                ok = False
                msg = "name too long"
    if ok:
        if p == None:
            ok = False
            msg = "price required"
        else:
            if p < 0:
                ok = False
                msg = "price negative"
            else:
                if p == 0:
                    ok = False
                    msg = "price zero"
    if ok:
        if q == None:
            ok = False
            msg = "qty required"
        else:
            if q <= 0:
                ok = False
                msg = "qty must be positive"
            else:
                if q > 10000:
                    ok = False
                    msg = "qty too large"
    if ok:
        if e == None or e == "":
            ok = False
            msg = "email required"
        else:
            if "@" not in e:
                ok = False
                msg = "invalid email"
    return ok, msg

def get_stats():
    # Duplicated logic
    total_orders = 0
    total_revenue = 0
    pending_count = 0
    confirmed_count = 0
    shipped_count = 0
    delivered_count = 0
    cancelled_count = 0
    for i in range(len(orders)):
        total_orders = total_orders + 1
        total_revenue = total_revenue + calc(orders[i])
        if orders[i]['status'] == 'pending':
            pending_count = pending_count + 1
        if orders[i]['status'] == 'confirmed':
            confirmed_count = confirmed_count + 1
        if orders[i]['status'] == 'shipped':
            shipped_count = shipped_count + 1
        if orders[i]['status'] == 'delivered':
            delivered_count = delivered_count + 1
        if orders[i]['status'] == 'cancelled':
            cancelled_count = cancelled_count + 1
    stats = {}
    stats['total'] = total_orders
    stats['revenue'] = total_revenue
    stats['pending'] = pending_count
    stats['confirmed'] = confirmed_count
    stats['shipped'] = shipped_count
    stats['delivered'] = delivered_count
    stats['cancelled'] = cancelled_count
    return stats

def search(keyword):
    # Duplicated iteration pattern
    result = []
    for i in range(len(orders)):
        if keyword.lower() in orders[i]['name'].lower():
            result.append(orders[i])
    return result
