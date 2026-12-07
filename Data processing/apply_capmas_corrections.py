import glob, os, re, sys
import pandas as pd

META = ['governorate_ar', 'governorate_en', 'row_type', 'year', 'table_no', 'season', 'source', 'qc']
TABLE_NO = {'winter': 6, 'summer': 8, 'nile': 10, 'fruit': 12, 'all_seasons': 21}


def load_tables(in_dir):
    tabs = {}
    for f in sorted(glob.glob(os.path.join(in_dir, 'capmas_*_wide.csv'))):
        m = re.fullmatch(r'capmas_(\d{4})_([a-z_]+)_wide\.csv', os.path.basename(f))
        if not m:
            continue
        df = pd.read_csv(f, keep_default_na=False)
        df['corrected'] = False
        tabs[(int(m.group(1)), m.group(2))] = df
    return tabs


def apply(tabs, corr):
    corr = corr[corr['action'] != 'flag']
    for action in ['rename', 'set_cell', 'add_row']:
        for _, c in corr[corr['action'] == action].iterrows():
            key = (int(c['year']), c['season'])
            df = tabs[key]
            if action == 'rename':
                m = (df['governorate_ar'] == c['governorate_ar'])
                if c['old_value'] != '':
                    m &= (df['governorate_en'] == c['old_value'])
                assert m.sum() >= 1, f'rename target not found: {dict(c)}'
                df.loc[m, 'governorate_en'] = c['new_value']
                df.loc[m, 'corrected'] = True
            elif action == 'set_cell':
                m = (df['governorate_en'] == c['governorate_en'])
                assert m.sum() == 1, f'set_cell row not unique/found: {dict(c)}'
                df.loc[m, c['column']] = float(c['new_value'])
                df.loc[m, 'corrected'] = True
            else: 
                m = (df['governorate_en'] == c['governorate_en'])
                if m.sum() == 0:
                    new = {col: 0.0 for col in df.columns}
                    new.update(governorate_ar=c['governorate_ar'], governorate_en=c['governorate_en'],
                              row_type=c['row_type'], year=key[0], table_no=TABLE_NO[key[1]],
                              season=key[1], source='CAPMAS', qc='review', corrected=True)
                    df.loc[len(df)] = new
                    tabs[key] = df
                    m = (df['governorate_en'] == c['governorate_en'])
                df.loc[m, c['column']] = float(c['new_value'])
    return tabs


def validate(tabs, tol=0.005):
    """Governorate sums vs grand total, and row additivity (total = sum of parts)."""
    issues = []
    for (y, s), df in sorted(tabs.items()):
        cols = [c for c in df.columns if c not in META + ['corrected']]
        g, t = df[df.row_type == 'governorate'], df[df.row_type == 'grand_total']
        if len(t) == 1:
            for c in cols:
                tv, sv = float(t[c].iloc[0]), g[c].astype(float).sum()
                if tv and abs(sv - tv) / tv > tol:
                    issues.append((y, s, 'column_sum', c, round(sv), round(tv)))
        else:
            issues.append((y, s, 'no_grand_total', '', len(t), 1))
        for _, r in df.iterrows():
            v = {c: float(r[c]) for c in cols}
            if 'winter_canals' in v:
                chk = [('total_canals', sum(v[k] for k in ['winter_canals', 'summer_canals', 'nile_canals', 'fruit_canals']), v['total_canals']),
                       ('total_aswan', sum(v[k] for k in ['winter_aswan', 'summer_aswan', 'nile_aswan', 'fruit_aswan']), v['total_aswan'])]
            elif 'total_feddan' in v:
                chk = [('total_feddan', v['deciduous_feddan'] + v['permanent_feddan'], v['total_feddan']),
                       ('total_water', v['deciduous_water'] + v['permanent_water'], v['total_water'])]
            else:
                chk = [('total', sum(v[k] for k in cols if k != 'total'), v['total'])]
            for name, sv, tv in chk:
                if tv and abs(sv - tv) / tv > 0.01:
                    issues.append((y, s, 'row_additivity', f"{r['governorate_en'] or r['governorate_ar']}:{name}", round(sv), round(tv)))
    return pd.DataFrame(issues, columns=['year', 'season', 'check', 'where', 'computed', 'printed'])


def to_long(tabs):
    parts = []
    keep = ['year', 'table_no', 'season', 'source', 'governorate_ar', 'governorate_en', 'row_type', 'qc', 'corrected']
    for (y, s), df in sorted(tabs.items()):
        long = df.melt(id_vars=keep, var_name='variable', value_name='value')
        long['unit'] = ['feddan' if v.endswith('_feddan') else 'thousand_m3' for v in long['variable']]
        parts.append(long)
    return pd.concat(parts, ignore_index=True)


if __name__ == '__main__':
    in_dir, corr_csv, out_dir = sys.argv[1:4]
    os.makedirs(out_dir, exist_ok=True)
    tabs = load_tables(in_dir)
    before = validate(tabs)
    tabs = apply(tabs, pd.read_csv(corr_csv, keep_default_na=False))
    after = validate(tabs)
    for (y, s), df in tabs.items():
        df.to_csv(os.path.join(out_dir, f'capmas_{y}_{s}_wide_corrected.csv'), index=False, encoding='utf-8-sig')
    to_long(tabs).to_csv(os.path.join(out_dir, 'capmas_all_tables_long_corrected.csv'), index=False, encoding='utf-8-sig')
    after.to_csv(os.path.join(out_dir, 'remaining_issues.csv'), index=False, encoding='utf-8-sig')
    print(f'tables: {len(tabs)} | issues before: {len(before)} | after: {len(after)}')
