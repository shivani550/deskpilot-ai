INSERT INTO employees
(employee_id, name, department)
VALUES
('E101', 'Shijog', 'Engineering'),
('E102', 'Kimbal', 'HR'),
('E103', 'Donna', 'IT'),
('E104', 'Meera', 'Finance'),
('E105', 'Rahul', 'Engineering')
ON CONFLICT (employee_id) DO NOTHING;


INSERT INTO leave_balances
(employee_id, total_leaves, used_leaves)
VALUES
('E101', 24, 12),
('E102', 24, 16),
('E103', 24, 9),
('E104', 24, 4),
('E105', 24, 20)
ON CONFLICT (employee_id) DO NOTHING;


INSERT INTO it_assets
(asset_id, employee_id, asset_type, asset_name)
VALUES
('A001', 'E101', 'Laptop', 'Dell Latitude'),
('A002', 'E102', 'Laptop', 'HP EliteBook'),
('A003', 'E101', 'Monitor', 'Dell 24-inch'),
('A004', 'E103', 'Laptop', 'Lenovo ThinkPad'),
('A005', 'E104', 'Laptop', 'HP ProBook')
ON CONFLICT (asset_id) DO NOTHING;