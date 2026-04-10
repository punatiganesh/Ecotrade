# Admin Product Verification System - Implementation Plan & Steps

## Current Status

✅ **Analysis Complete** - Ready for implementation

## Detailed Implementation Steps

### Step 1: Backend Changes (app.py) - HIGH PRIORITY

```
1. In add_product(): Change status='pending' instead of default 'available'
   - Product(status='pending')

2. Update /admin/products route:
   - Query: Product.query.filter_by(status='pending').all()
   - Only show pending products

3. Add new routes:
   @admin_required
   @app.route('/admin/approve/<int:product_id>')
   def approve_product(product_id):
     product = Product.query.get_or_404(product_id)
     product.status = 'approved'
     db.session.commit()
     create_notification(product.seller_id, 'Product Approved', f'Your product "{product.name}" is now live!')
     flash('Approved!')
     return redirect(url_for('admin_products'))

   @app.route('/admin/reject/<int:product_id>')
   def reject_product(product_id):
     product = Product.query.get_or_404(product_id)
     product.status = 'rejected'
     db.session.commit()
     create_notification(product.seller_id, 'Product Rejected', f'Your product "{product.name}" was rejected. Please edit and resubmit.')
     flash('Rejected!')
     return redirect(url_for('admin_products'))
```

### Step 2: Admin Template Update (templates/admin_products.html)

```
1. Change title to "Pending Products - Awaiting Approval"
2. Add status badge: <span class="badge bg-warning">Pending Review</span>
3. Replace Remove button with:
   <a href="/admin/approve/{{ product.id }}" class="btn btn-success btn-sm">✅ Approve</a>
   <a href="/admin/reject/{{ product.id }}" class="btn btn-danger btn-sm">❌ Reject</a>
```

### Step 3: Verify Buyer Views

```
✅ Already filtered:
- index(): ORDER BY created_at DESC (add WHERE status='approved')
- buy_items(): WHERE p.status = 'available' → 'approved'
- search(): WHERE p.status = 'approved'
```

### Step 4: Testing Checklist

```
[ ] Create product → Check status='pending' in DB
[ ] Admin login → /admin/products shows only pending
[ ] Approve product → Status='approved', visible to buyers
[ ] Reject product → Status='rejected', hidden
[ ] Seller gets notification
[ ] Buyer listings only show 'approved'
```

### Step 5: Database Verification

```bash
sqlite3 database.db "SELECT id, name, status FROM products;"
```

## Priority Order

1. **app.py** changes (30 min)
2. **admin_products.html** (10 min)
3. **Test flow** (15 min)
4. **Commit & PR**

**Next Action**: Edit `app.py` first - read file contents confirmed, ready for precise diff edits.

**Estimated Time**: 1 hour total implementation + testing
