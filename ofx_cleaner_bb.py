#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Conversor OFX — v4.0
Melhorias v4:
  1. FIX: Viewer exibe transações do arquivo original ao selecionar na lista
          (carregamento automático ao adicionar 1 arquivo; exibição correta
           mesmo quando o OFX não contém tag <NAME>)
  2. FIX: Tamanho de fonte global — afeta labels, botões, listbox, log e viewers
  3. FIX: Bandeiras reais usando canvas Tk (não depende de fonte emoji do SO)
  4. NEW: Gráficos disponíveis para arquivo original OU convertido — usuário
          escolhe qual analisar via radio buttons na janela de gráficos
"""

import re
import threading
from pathlib import Path
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
except ImportError:
    raise SystemExit("Tkinter não encontrado. Instale: sudo apt install python3-tk")

try:
    import matplotlib
    matplotlib.use('TkAgg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.ticker as mticker
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Traduções
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LANGS = {
    'pt': {
        'flag': 'BR', 'flag_colors': ('#009c3b', '#ffdf00', '#002776'), 'name': 'Português',
        'title': 'Conversor OFX — Banco do Brasil',
        'subtitle': 'Reordena campos · Limpa MEMO · Filtra transações',
        'lang_label': 'Idioma:',
        'filter_label': 'Filtros:',
        'remover_rf': 'Remover Rende Fácil',
        'remover_sd': 'Remover Saldo do dia',
        'found': 'encontrada(s)',
        'files_title': 'Arquivos selecionados',
        'no_files': 'Nenhum arquivo',
        'n_files': '{n} arquivo(s)',
        'add': '+ Adicionar',
        'remove': '− Remover',
        'clear': 'Limpar',
        'convert': '  Converter  ',
        'ready': 'Pronto. Adicione arquivos OFX para começar.',
        'added': '+ {n} arquivo(s) adicionado(s).',
        'list_cleared': 'Lista limpa.',
        'converting': 'Convertendo {n} arquivo(s)...',
        'ok_line': '    OK  {detail}  →  {name}',
        'err_line': '    ERRO: {msg}',
        'summary': 'Concluído: {ok}/{total} arquivo(s), {proc} transação(ões) mantida(s)',
        'rf_removed': '{n} Rende Fácil removida(s)',
        'sd_removed': '{n} Saldo removido(s)',
        'warn_no_files': 'Adicione ao menos um arquivo OFX.',
        'done_title': 'Conversão concluída',
        'done_body': '{ok} de {total} arquivo(s) convertido(s).\n{proc} transação(ões) mantida(s).\n',
        'done_rf': '{n} Rende Fácil removida(s).\n',
        'done_sd': '{n} Saldo do dia removido(s).\n',
        'done_path': '\nArquivos salvos na mesma pasta dos originais.',
        'viewer_orig': '📄 Arquivo Original',
        'viewer_conv': '✅ Arquivo Convertido',
        'viewer_hint': 'Selecione um arquivo na lista e clique em Converter para visualizar.',
        'viewer_empty': '(sem conteúdo ainda — clique em Converter)',
        'select_hint': 'Clique em  + Adicionar  para escolher os arquivos .ofx',
        'transactions': 'transação(ões)',
        'font_size': 'Tamanho do texto:',
        'charts_btn': '📊 Gráficos',
        'charts_title': 'Análise de Gastos',
        'no_data_charts': 'Adicione e selecione um arquivo OFX primeiro.',
        'charts_source_orig': 'Original',
        'charts_source_conv': 'Convertido',
        'charts_source_label': 'Analisar:',
        'charts_no_conv': '(converta o arquivo para habilitar)',
        'col_date': 'Data',
        'col_desc': 'Descrição',
        'col_amount': 'Valor (R$)',
        'col_type': 'Tipo',
        'income': 'Entrada',
        'expense': 'Saída',
        'diff_added': '✚ adicionada',
        'diff_removed': '✖ removida',
        'diff_changed': '~ alterada',
    },
    'en': {
        'flag': 'US', 'flag_colors': ('#B22234', '#FFFFFF', '#3C3B6E'), 'name': 'English',
        'title': 'OFX Converter — Banco do Brasil',
        'subtitle': 'Reorders fields · Cleans MEMO · Filters transactions',
        'lang_label': 'Language:',
        'filter_label': 'Filters:',
        'remover_rf': 'Remove Rende Fácil',
        'remover_sd': 'Remove Daily Balance',
        'found': 'found',
        'files_title': 'Selected files',
        'no_files': 'No files',
        'n_files': '{n} file(s)',
        'add': '+ Add',
        'remove': '− Remove',
        'clear': 'Clear',
        'convert': '  Convert  ',
        'ready': 'Ready. Add OFX files to get started.',
        'added': '+ {n} file(s) added.',
        'list_cleared': 'List cleared.',
        'converting': 'Converting {n} file(s)...',
        'ok_line': '    OK  {detail}  →  {name}',
        'err_line': '    ERROR: {msg}',
        'summary': 'Done: {ok}/{total} file(s), {proc} transaction(s) kept',
        'rf_removed': '{n} Rende Fácil removed',
        'sd_removed': '{n} Balance removed',
        'warn_no_files': 'Please add at least one OFX file.',
        'done_title': 'Conversion complete',
        'done_body': '{ok} of {total} file(s) converted.\n{proc} transaction(s) kept.\n',
        'done_rf': '{n} Rende Fácil removed.\n',
        'done_sd': '{n} Daily Balance removed.\n',
        'done_path': '\nFiles saved in the same folder as the originals.',
        'viewer_orig': '📄 Original File',
        'viewer_conv': '✅ Converted File',
        'viewer_hint': 'Select a file from the list and click Convert to preview.',
        'viewer_empty': '(no content yet — click Convert)',
        'select_hint': 'Click  + Add  to choose .ofx files',
        'transactions': 'transaction(s)',
        'font_size': 'Text size:',
        'charts_btn': '📊 Charts',
        'charts_title': 'Spending Analysis',
        'no_data_charts': 'Add and select an OFX file first.',
        'charts_source_orig': 'Original',
        'charts_source_conv': 'Converted',
        'charts_source_label': 'Analyze:',
        'charts_no_conv': '(convert the file to enable)',
        'col_date': 'Date',
        'col_desc': 'Description',
        'col_amount': 'Amount (R$)',
        'col_type': 'Type',
        'income': 'Income',
        'expense': 'Expense',
        'diff_added': '✚ added',
        'diff_removed': '✖ removed',
        'diff_changed': '~ changed',
    },
    'es': {
        'flag': 'BO', 'flag_colors': ('#D52B1E', '#F4E400', '#007934'), 'name': 'Español',
        'title': 'Conversor OFX — Banco do Brasil',
        'subtitle': 'Reordena campos · Limpia MEMO · Filtra transacciones',
        'lang_label': 'Idioma:',
        'filter_label': 'Filtros:',
        'remover_rf': 'Eliminar Rende Fácil',
        'remover_sd': 'Eliminar Saldo del día',
        'found': 'encontrada(s)',
        'files_title': 'Archivos seleccionados',
        'no_files': 'Ningún archivo',
        'n_files': '{n} archivo(s)',
        'add': '+ Agregar',
        'remove': '− Quitar',
        'clear': 'Limpiar',
        'convert': '  Convertir  ',
        'ready': 'Listo. Agregue archivos OFX para comenzar.',
        'added': '+ {n} archivo(s) agregado(s).',
        'list_cleared': 'Lista limpiada.',
        'converting': 'Convirtiendo {n} archivo(s)...',
        'ok_line': '    OK  {detail}  →  {name}',
        'err_line': '    ERROR: {msg}',
        'summary': 'Listo: {ok}/{total} archivo(s), {proc} transacción(es) conservada(s)',
        'rf_removed': '{n} Rende Fácil eliminada(s)',
        'sd_removed': '{n} Saldo eliminado(s)',
        'warn_no_files': 'Agregue al menos un archivo OFX.',
        'done_title': 'Conversión completada',
        'done_body': '{ok} de {total} archivo(s) convertido(s).\n{proc} transacción(es) conservada(s).\n',
        'done_rf': '{n} Rende Fácil eliminada(s).\n',
        'done_sd': '{n} Saldo del día eliminado(s).\n',
        'done_path': '\nArchivos guardados en la misma carpeta que los originales.',
        'viewer_orig': '📄 Archivo Original',
        'viewer_conv': '✅ Archivo Convertido',
        'viewer_hint': 'Seleccione un archivo de la lista y haga clic en Convertir para previsualizar.',
        'viewer_empty': '(sin contenido aún — haga clic en Convertir)',
        'select_hint': 'Haga clic en  + Agregar  para elegir archivos .ofx',
        'transactions': 'transacción(es)',
        'font_size': 'Tamaño de texto:',
        'charts_btn': '📊 Gráficos',
        'charts_title': 'Análisis de Gastos',
        'no_data_charts': 'Agregue y seleccione un archivo OFX primero.',
        'charts_source_orig': 'Original',
        'charts_source_conv': 'Convertido',
        'charts_source_label': 'Analizar:',
        'charts_no_conv': '(convierta el archivo para habilitar)',
        'col_date': 'Fecha',
        'col_desc': 'Descripción',
        'col_amount': 'Valor (R$)',
        'col_type': 'Tipo',
        'income': 'Ingreso',
        'expense': 'Gasto',
        'diff_added': '✚ agregada',
        'diff_removed': '✖ eliminada',
        'diff_changed': '~ modificada',
    },
}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Lógica de conversão
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _get(tag, block):
    # Suporta tanto tags fechadas (<TAG>val</TAG>) quanto abertas (<TAG>val\n) — SGML
    m = re.search(r'<' + tag + r'>([^<]*)</' + tag + r'>', block, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m = re.search(r'<' + tag + r'>([^\n<]*)', block, re.IGNORECASE)
    return m.group(1).strip() if m else ''

def _tag(tag, value):
    if not value.strip():
        return ''
    return f'              <{tag}>{value}</{tag}>\n'

RE_DATA_HORA = re.compile(r'^\d{2}/\d{2}\s+\d{2}:\d{2}\s+')
RE_DATA      = re.compile(r'^\d{2}/\d{2}\s+')
RE_BANCO_AG  = re.compile(r'^\d{3}\s+\d+\s+\d{8,}\s*')

def limpar_memo(memo_raw):
    s = memo_raw.strip()
    s = RE_DATA_HORA.sub('', s)
    s = RE_DATA.sub('', s)
    s = RE_BANCO_AG.sub('', s)
    s = re.sub(r'^\d{9,}\s+', '', s)
    s = re.sub(r'\s*-\s*Data balanc\..*$', '', s, flags=re.IGNORECASE)
    return s.strip()

def formatar_memo(tipo, memo_raw):
    nome = limpar_memo(memo_raw)
    return nome if nome else tipo

def is_rende_facil(block):
    nome = _get('NAME', block)
    memo = _get('MEMO', block)
    return 'rende' in nome.lower() or 'rende' in memo.lower()

def is_saldo_dia(block):
    nome = _get('NAME', block)
    memo = _get('MEMO', block)
    return 'saldo' in nome.lower() or 'saldo' in memo.lower()

def reordenar_transacao(block, contador):
    trntype  = _get('TRNTYPE',  block)
    dtposted = _get('DTPOSTED', block)
    trnamt   = _get('TRNAMT',   block)
    fitid    = _get('FITID',    block)
    tipo     = _get('NAME',     block)
    memo_raw = _get('MEMO',     block)

    if not fitid:
        contador[0] += 1
        fitid = f'AUTO_{contador[0]:06d}'

    memo_final = formatar_memo(tipo, memo_raw) if memo_raw else (tipo or trntype)

    novo  = '            <STMTTRN>\n'
    novo += _tag('TRNTYPE',  trntype)
    novo += _tag('TRNAMT',   trnamt)
    novo += _tag('MEMO',     memo_final)
    novo += _tag('DTPOSTED', dtposted)
    novo += _tag('FITID',    fitid)
    novo += '            </STMTTRN>'
    return novo

def sanitize_filename(name):
    p = Path(name)
    stem = re.sub(r'\s+', '_', p.stem)
    stem = re.sub(r'[^\w\-]', '', stem)
    return f'{stem}_convertido{p.suffix}'

def read_file(path):
    for enc in ('utf-8', 'windows-1252', 'latin-1'):
        try:
            with open(path, 'r', encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    return None

def analisar_arquivo(input_path):
    content = read_file(input_path)
    if not content:
        return 0, 0
    blocos = re.findall(r'<STMTTRN>.*?</STMTTRN>', content, re.DOTALL)
    rf = sum(1 for b in blocos if is_rende_facil(b))
    sd = sum(1 for b in blocos if is_saldo_dia(b))
    return rf, sd

def convert_ofx(input_path, remover_rf, remover_sd):
    content = read_file(input_path)
    if content is None:
        return False, '', 'Encoding desconhecido', 0, 0, 0, ''

    contador = [0]
    rem_rf   = [0]
    rem_sd   = [0]

    def processar(m):
        block = m.group(0)
        if remover_rf and is_rende_facil(block):
            rem_rf[0] += 1
            return ''
        if remover_sd and is_saldo_dia(block):
            rem_sd[0] += 1
            return ''
        return reordenar_transacao(block, contador)

    converted = re.sub(r'<STMTTRN>.*?</STMTTRN>', processar, content, flags=re.DOTALL)
    n = len(re.findall(r'<STMTTRN>', converted))
    out_path = Path(input_path).parent / sanitize_filename(Path(input_path).name)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(converted)

    return True, str(out_path), str(n), n, rem_rf[0], rem_sd[0], converted


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Parser amigável de OFX → lista de transações
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def parse_ofx_transactions(content):
    """Extrai transações do OFX e retorna lista de dicts.
    Suporta tanto SGML aberto (<TAG>val\n) quanto XML fechado (<TAG>val</TAG>).
    """
    blocos = re.findall(r'<STMTTRN>.*?</STMTTRN>', content, re.DOTALL)
    txns = []
    for b in blocos:
        dtposted = _get('DTPOSTED', b)
        trnamt   = _get('TRNAMT',   b)
        memo     = _get('MEMO',     b)
        fitid    = _get('FITID',    b)
        trntype  = _get('TRNTYPE',  b)
        name     = _get('NAME',     b)

        date_str = dtposted[:8] if len(dtposted) >= 8 else dtposted
        try:
            dt = datetime.strptime(date_str, '%Y%m%d')
            date_fmt = dt.strftime('%d/%m/%Y')
        except Exception:
            date_fmt = date_str

        try:
            amount = float(trnamt.replace(',', '.'))
        except Exception:
            amount = 0.0

        # Descrição: memo limpo > name > tipo
        raw_desc = memo if memo else name
        desc = limpar_memo(raw_desc) if raw_desc else '—'
        if not desc:
            desc = trntype or '—'

        txns.append({
            'date': date_fmt,
            'date_raw': date_str,
            'amount': amount,
            'amount_str': trnamt,
            'desc': desc,
            'type': trntype,
            'fitid': fitid,
            'memo_raw': memo,
        })
    return txns

def parse_ofx_header(content):
    """Extrai informações de cabeçalho do OFX."""
    info = {}
    m = re.search(r'<ORG>(.*?)</ORG>', content, re.IGNORECASE)
    if not m:
        m = re.search(r'<ORG>([^\n<]*)', content, re.IGNORECASE)
    if m: info['bank'] = m.group(1).strip()

    for tag, key in [('ACCTID', 'account'), ('BRANCHID', 'branch')]:
        m = re.search(r'<' + tag + r'>([^<\n]*)', content, re.IGNORECASE)
        if m: info[key] = m.group(1).strip()

    for tag, key in [('DTSTART', 'dtstart'), ('DTEND', 'dtend')]:
        m = re.search(r'<' + tag + r'>([^<\n]*)', content, re.IGNORECASE)
        if m:
            d = m.group(1).strip()[:8]
            try: info[key] = datetime.strptime(d, '%Y%m%d').strftime('%d/%m/%Y')
            except: info[key] = d

    m = re.search(r'<BALAMT>([^<\n]*)', content, re.IGNORECASE)
    if m:
        try: info['balance'] = f"R$ {float(m.group(1).strip()):,.2f}".replace(',','X').replace('.',',').replace('X','.')
        except: info['balance'] = m.group(1).strip()

    m = re.search(r'<CURDEF>([^<\n]*)', content, re.IGNORECASE)
    if m: info['currency'] = m.group(1).strip()
    return info


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Paleta
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

BG        = '#F5F7FA'
SURFACE   = '#FFFFFF'
BORDER    = '#DDE3ED'
TEXT      = '#1A202C'
SUBTEXT   = '#64748B'
ACCENT    = '#2563EB'
SUCCESS   = '#16A34A'
DANGER    = '#DC2626'
DANGER_L  = '#FEF2F2'
LIST_SEL  = '#DBEAFE'
LIST_TXT  = '#1E40AF'
INFO_BG   = '#F0FDF4'
INFO_FG   = '#166534'
INFO_BD   = '#86EFAC'

VIEWER_BG          = '#FAFBFC'
VIEWER_FG          = '#1A202C'
VIEWER_ORIG_HDR    = '#2563EB'
VIEWER_CONV_HDR    = '#16A34A'
VIEWER_BORDER_ORIG = '#BFDBFE'
VIEWER_BORDER_CONV = '#BBF7D0'

DIFF_ADDED      = '#D1FAE5'
DIFF_REMOVED    = '#FEE2E2'
DIFF_CHANGED    = '#FEF3C7'
DIFF_ADDED_FG   = '#065F46'
DIFF_REMOVED_FG = '#991B1B'
DIFF_CHANGED_FG = '#92400E'

ROW_EVEN = '#FFFFFF'
ROW_ODD  = '#F8FAFC'
ROW_IN   = '#F0FFF4'
ROW_OUT  = '#FFF5F5'

def _hover(color, amount=20):
    try:
        r = max(0, int(color[1:3], 16) - amount)
        g = max(0, int(color[3:5], 16) - amount)
        b = max(0, int(color[5:7], 16) - amount)
        return f'#{r:02x}{g:02x}{b:02x}'
    except Exception:
        return color


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Botão de seleção de idioma — sigla + nome, sem dependência de emoji/fonte
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LANG_CODE_LABEL = {'pt': 'PT', 'en': 'EN', 'es': 'ES'}

class FlagButton(tk.Frame):
    """Botão de idioma: badge [PT] azul + nome. Ativo: badge laranja, nome bold azul."""
    def __init__(self, parent, code, name, command, font_size=10, **kw):
        super().__init__(parent, bg=BG, cursor='hand2', **kw)
        self._code    = code
        self._command = command
        self._active  = False
        self._fs      = font_size

        # Badge com a sigla — fundo azul, texto branco
        self._badge = tk.Label(self,
                               text=LANG_CODE_LABEL.get(code, code.upper()),
                               font=('Helvetica', font_size, 'bold'),
                               fg='#FFFFFF', bg=ACCENT,
                               padx=6, pady=2, cursor='hand2')
        self._badge.pack(side='left', padx=(4, 5))

        # Nome do idioma
        self._lbl = tk.Label(self, text=name,
                              font=('Helvetica', font_size),
                              fg=SUBTEXT, bg=BG, cursor='hand2')
        self._lbl.pack(side='left', padx=(0, 8))

        for w in [self, self._badge, self._lbl]:
            w.bind('<Button-1>', lambda e: self._command())
            w.bind('<Enter>', self._on_enter)
            w.bind('<Leave>', self._on_leave)

    def set_active(self, active):
        self._active = active
        if active:
            self._badge.config(bg='#EA580C', fg='#FFFFFF')
            self._lbl.config(fg=ACCENT, font=('Helvetica', self._fs, 'bold'), bg=BG)
        else:
            self._badge.config(bg=ACCENT, fg='#FFFFFF')
            self._lbl.config(fg=SUBTEXT, font=('Helvetica', self._fs), bg=BG)

    def update_font(self, size):
        self._fs = size
        self._badge.config(font=('Helvetica', size, 'bold'))
        bold = 'bold' if self._active else 'normal'
        self._lbl.config(font=('Helvetica', size, bold))

    def _on_enter(self, e):
        if not self._active:
            self._lbl.config(fg=TEXT)

    def _on_leave(self, e):
        if not self._active:
            self._lbl.config(fg=SUBTEXT)


class Btn(tk.Button):
    def __init__(self, parent, text, bg, fg, command,
                 bold=False, padx=14, pady=6, font_size=10, **kw):
        f = ('Helvetica', font_size, 'bold' if bold else 'normal')
        super().__init__(
            parent, text=text, bg=bg, fg=fg,
            font=f, relief='flat', bd=0,
            activebackground=_hover(bg), activeforeground=fg,
            cursor='hand2', padx=padx, pady=pady,
            command=command, **kw
        )
        self._bg  = bg
        self._bgh = _hover(bg)
        self._font_size = font_size
        self._bold = bold
        self.bind('<Enter>', lambda e: self.config(bg=self._bgh))
        self.bind('<Leave>', lambda e: self.config(bg=self._bg))

    def update_font(self, size):
        self._font_size = size
        self.config(font=('Helvetica', size, 'bold' if self._bold else 'normal'))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Janela de Gráficos  [FIX #4: escolha original/convertido]
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class ChartsWindow(tk.Toplevel):
    def __init__(self, parent, orig_content, conv_content, lang_key='pt'):
        super().__init__(parent)
        self._lang_key = lang_key
        self._orig_content = orig_content
        self._conv_content = conv_content
        self.title(LANGS[lang_key]['charts_title'])
        self.configure(bg=BG)
        self.geometry('1100x740')
        self.resizable(True, True)

        T = LANGS[lang_key]

        if not orig_content and not conv_content:
            tk.Label(self, text=T['no_data_charts'],
                     font=('Helvetica', 12), fg=SUBTEXT, bg=BG).pack(expand=True)
            return

        if not HAS_MPL:
            tk.Label(self, text='matplotlib não instalado.\nRode: pip install matplotlib',
                     font=('Helvetica', 12), fg=DANGER, bg=BG).pack(expand=True)
            return

        # ── Barra de controle de fonte
        ctrl = tk.Frame(self, bg=BG)
        ctrl.pack(fill='x', padx=16, pady=(10, 4))

        # Radio buttons: Original / Convertido
        tk.Label(ctrl, text=T['charts_source_label'],
                 font=('Helvetica', 10, 'bold'), fg=TEXT, bg=BG).pack(side='left', padx=(0, 8))

        self._source_var = tk.StringVar(value='orig' if orig_content else 'conv')

        rb_orig = tk.Radiobutton(ctrl, text=T['charts_source_orig'],
                                  variable=self._source_var, value='orig',
                                  font=('Helvetica', 10), fg=TEXT, bg=BG,
                                  activebackground=BG, selectcolor=BG,
                                  cursor='hand2',
                                  command=self._rebuild,
                                  state='normal' if orig_content else 'disabled')
        rb_orig.pack(side='left', padx=(0, 6))

        conv_label = T['charts_source_conv']
        if not conv_content:
            conv_label += '  ' + T['charts_no_conv']
        rb_conv = tk.Radiobutton(ctrl, text=conv_label,
                                  variable=self._source_var, value='conv',
                                  font=('Helvetica', 10), fg=TEXT, bg=BG,
                                  activebackground=BG, selectcolor=BG,
                                  cursor='hand2',
                                  command=self._rebuild,
                                  state='normal' if conv_content else 'disabled')
        rb_conv.pack(side='left', padx=(0, 16))

        # Separador
        tk.Frame(self, bg=BORDER, height=1).pack(fill='x', padx=16)

        # Área de gráficos
        self._chart_frame = tk.Frame(self, bg=BG)
        self._chart_frame.pack(fill='both', expand=True)

        self._canvas_widget = None
        self._rebuild()

    def _get_transactions(self):
        src = self._source_var.get()
        content = self._orig_content if src == 'orig' else self._conv_content
        if not content:
            return []
        return parse_ofx_transactions(content)

    def _rebuild(self):
        if self._canvas_widget:
            self._canvas_widget.destroy()
            self._canvas_widget = None

        txns = self._get_transactions()
        if not txns:
            lbl = tk.Label(self._chart_frame,
                           text=LANGS[self._lang_key]['no_data_charts'],
                           font=('Helvetica', 11), fg=SUBTEXT, bg=BG)
            lbl.pack(expand=True)
            self._canvas_widget = lbl
            return

        self._build_charts(txns)

    def _build_charts(self, txns):
        T = LANGS[self._lang_key]

        entradas = [t for t in txns if t['amount'] > 0]
        saidas   = [t for t in txns if t['amount'] < 0]

        total_in  = sum(t['amount'] for t in entradas)
        total_out = abs(sum(t['amount'] for t in saidas))
        categorias = _categorizar(saidas)

        src_label = T['charts_source_orig'] if self._source_var.get() == 'orig' else T['charts_source_conv']
        title = f"{T['charts_title']}  —  {src_label}"

        # ── Paleta elegante
        C_IN     = '#10B981'   # verde esmeralda
        C_OUT    = '#F43F5E'   # vermelho rosado
        C_ACCENT = '#6366F1'   # índigo
        C_WARM   = '#F59E0B'   # âmbar
        C_BG     = '#F8FAFC'
        C_CARD   = '#FFFFFF'
        C_GRID   = '#E2E8F0'
        C_TEXT   = '#1E293B'
        C_SUB    = '#64748B'
        PALETTE  = ['#6366F1','#10B981','#F59E0B','#F43F5E',
                    '#3B82F6','#8B5CF6','#EC4899','#14B8A6']

        fig = plt.Figure(figsize=(16, 9), facecolor=C_BG)
        fig.suptitle(title, fontsize=14, fontweight='bold', color=C_TEXT, y=0.97)

        gs = fig.add_gridspec(2, 3, hspace=0.52, wspace=0.40,
                              left=0.06, right=0.97, top=0.91, bottom=0.09)

        def _style_ax(ax, title_text):
            ax.set_facecolor(C_CARD)
            ax.set_title(title_text, fontsize=10.5, fontweight='bold',
                         color=C_TEXT, pad=10)
            ax.tick_params(colors=C_SUB, labelsize=8)
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.grid(axis='y', color=C_GRID, linewidth=0.8, zorder=0)
            # sombra simulada via patch de fundo
            ax.patch.set_linewidth(0)

        # ─ 1. Barras: Entradas vs Saídas
        ax1 = fig.add_subplot(gs[0, 0])
        vals_bar = [total_in, total_out]
        bars = ax1.bar(['Entradas', 'Saídas'], vals_bar,
                       color=[C_IN, C_OUT], width=0.45,
                       edgecolor='white', linewidth=1.5,
                       zorder=3)
        # gradiente simulado: barra mais clara no topo
        for bar, col in zip(bars, [C_IN, C_OUT]):
            ax1.bar(bar.get_x(), bar.get_height(),
                    width=bar.get_width(), color=col,
                    alpha=0.01, zorder=1)
        _style_ax(ax1, 'Entradas × Saídas')
        ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f'R${v:,.0f}'))
        ax1.set_xlim(-0.5, 1.5)
        for bar, val in zip(bars, vals_bar):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(vals_bar)*0.02,
                     f'R${val:,.2f}', ha='center', va='bottom',
                     fontsize=8.5, fontweight='bold', color=C_TEXT)

        # ─ 2. Donut: categorias de gastos
        ax2 = fig.add_subplot(gs[0, 1])
        if categorias:
            labels_base = [c[0] for c in categorias[:7]]
            sizes = [c[1] for c in categorias[:7]]

            total_pie = sum(sizes)
            labels_com_pct = [f'{l} ({s/total_pie:.0%})' for l, s in zip(labels_base, sizes)]
            colors_pie = PALETTE[:len(labels_base)]

            # 1. Expandir e posicionar o donut
            wedges, _, autotexts = ax2.pie(
                sizes, labels=None, autopct='%1.0f%%',
                colors=colors_pie, startangle=90,
                pctdistance=0.82,
                radius=1.2,
                center=(0.85, 0), # Move o centro do gráfico para a direita (0.5 no eixo X)
                wedgeprops=dict(edgecolor='white', linewidth=2, width=0.45)
            )

            for at in autotexts:
                at.set_fontsize(8.5)
                at.set_color('white')
                at.set_fontweight('bold')

            # 2. Total no centro (ajustado para o novo centro do donut)
            ax2.text(0.85, 0, f'R${total_out:,.0f}',
                    ha='center', va='center',
                    fontsize=10, fontweight='bold', color=C_TEXT)

            # 3. Legenda vertical à esquerda
            ax2.legend(wedges, labels_com_pct,
                    loc='center left',           # Alinhamento vertical centralizado à esquerda
                    bbox_to_anchor=(-0.55, 0.5),     # Coordenadas: X bem à esquerda (-0.4), Y no centro (0)
                    ncol=1,                      # Uma única coluna
                    fontsize=8.5,
                    frameon=False,
                    labelcolor=C_SUB,
                    handletextpad=0.5,           # Espaço entre a cor e o texto
                    labelspacing=1.2)            # Espaço vertical entre cada item da legenda

        ax2.set_title('Categorias de Gastos',
             fontsize=10.5,
             fontweight='bold',
             color=C_TEXT,
             pad=10,   # Reduzido de 25 para 10
             y=0.98)   # Ajusta a posição vertical relativa ao eixo

        # ─ 3. Área: saldo acumulado
        ax3 = fig.add_subplot(gs[0, 2])
        txns_sorted = sorted(txns, key=lambda t: t['date_raw'])
        saldo = 0
        datas, saldos = [], []
        for t in txns_sorted:
            saldo += t['amount']
            datas.append(t['date'])
            saldos.append(saldo)
        xs = range(len(datas))
        ax3.plot(xs, saldos, color=C_ACCENT, linewidth=2, zorder=3)
        ax3.fill_between(xs, saldos, 0,
                         where=[s >= 0 for s in saldos],
                         alpha=0.20, color=C_IN, zorder=2)
        ax3.fill_between(xs, saldos, 0,
                         where=[s < 0 for s in saldos],
                         alpha=0.20, color=C_OUT, zorder=2)
        ax3.axhline(0, color=C_GRID, linewidth=1.2, zorder=1)
        # Marcador no último ponto
        if saldos:
            cor_fim = C_IN if saldos[-1] >= 0 else C_OUT
            ax3.scatter([len(saldos)-1], [saldos[-1]], color=cor_fim,
                        s=50, zorder=4)
        _style_ax(ax3, 'Saldo Acumulado')
        ax3.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f'R${v:,.0f}'))
        step = max(1, len(datas)//5)
        ax3.set_xticks(range(0, len(datas), step))
        ax3.set_xticklabels([datas[i] for i in range(0, len(datas), step)],
                            rotation=30, fontsize=7.5)

        # ─ 4. Top 10 maiores gastos — barras horizontais com gradiente de cor
        ax4 = fig.add_subplot(gs[1, :2])
        top10 = sorted(saidas, key=lambda t: t['amount'])[:10]
        top_labels = [t['desc'][:36] for t in top10]
        top_vals   = [abs(t['amount']) for t in top10]
        max_v = max(top_vals) if top_vals else 1
        # Cor proporcional ao valor
        bar_colors = [plt.cm.RdYlGn_r(0.2 + 0.7 * v / max_v) for v in top_vals]
        bars4 = ax4.barh(top_labels, top_vals,
                         color=bar_colors, height=0.58,
                         edgecolor='white', linewidth=1, zorder=3)
        _style_ax(ax4, 'Top 10 Maiores Gastos')
        ax4.grid(axis='x', color=C_GRID, linewidth=0.8, zorder=0)
        ax4.grid(axis='y', visible=False)
        ax4.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f'R${v:,.0f}'))
        ax4.invert_yaxis()
        ax4.tick_params(axis='y', labelsize=8.5)
        for bar, val in zip(bars4, top_vals):
            ax4.text(val + max_v * 0.01, bar.get_y() + bar.get_height()/2,
                     f'R${val:,.2f}', va='center', fontsize=8,
                     color=C_TEXT, fontweight='bold')
        # No final do bloco do ax4
            ax4.set_xlim(0, max_v * 1.2) # Dá 20% de espaço extra à direita para o texto R$
        # Logo após criar o ax4
        box = ax4.get_position()
        # [x0, y0, largura, altura] -> aumentamos o x0 para mover à direita
        ax4.set_position([box.x0 + 0.05, box.y0, box.width * 0.95, box.height])

        # ─ 5. Gastos por dia — barras com linha de tendência
        ax5 = fig.add_subplot(gs[1, 2])
        por_dia = {}
        for t in saidas:
            d = t['date']
            por_dia[d] = por_dia.get(d, 0) + abs(t['amount'])
        dias = sorted(por_dia.keys(), key=lambda d: datetime.strptime(d, '%d/%m/%Y'))
        vals5 = [por_dia[d] for d in dias]
        ax5.bar(range(len(dias)), vals5,
                color=C_WARM, alpha=0.85, edgecolor='white',
                linewidth=1.2, zorder=3)
        # Linha de média
        if vals5:
            media = sum(vals5) / len(vals5)
            ax5.axhline(media, color=C_OUT, linewidth=1.5,
                        linestyle='--', zorder=4, alpha=0.8)
            ax5.text(len(dias) - 0.5, media * 1.05,
                     f'méd R${media:,.0f}', ha='right',
                     fontsize=7.5, color=C_OUT, fontweight='bold')
        _style_ax(ax5, 'Gastos por Dia')
        ax5.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f'R${v:,.0f}'))
        step2 = max(1, len(dias)//6)
        ax5.set_xticks(range(0, len(dias), step2))
        ax5.set_xticklabels([dias[i][0:5] for i in range(0, len(dias), step2)],
                            rotation=45, fontsize=7.5)

        canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
        canvas.draw()
        w = canvas.get_tk_widget()
        w.pack(fill='both', expand=True, padx=10, pady=(4, 10))
        self._canvas_widget = w


def _categorizar(saidas):
    cats = {}
    keywords = {
        'Alimentação':  ['padaria', 'restaur', 'lanche', 'aliment', 'mercado', 'superm', 'ifood', 'pizza', 'burger'],
        'Transporte':   ['uber', 'taxi', 'combustiv', 'estacion', 'pedagio', 'sem parar', 'ônibus'],
        'Saúde':        ['farmacia', 'unimed', 'hospital', 'medic', 'plano de saude', 'clinica', 'sabesp'],
        'Educação':     ['escola', 'faculdade', 'universid', 'curso', 'girassol'],
        'Streaming':    ['netflix', 'spotify', 'prime', 'disney', 'globoplay', 'youtube'],
        'Moradia':      ['condomin', 'aluguel', 'agua', 'luz', 'energia', 'enel', 'gas'],
        'Cartão Créd.': ['cartao', 'nubank', 'itau', 'bradesco', 'santander'],
        'Celular':      ['vivo', 'claro', 'tim', 'oi', 'celular', 'internet'],
        'Transferência':['pix', 'transf', 'ted', 'doc'],
        'Boleto':       ['boleto', 'pagamento'],
        'Academia':     ['academia', 'fitness', 'forma'],
    }
    for t in saidas:
        desc_lower = t['desc'].lower()
        matched = False
        for cat, kws in keywords.items():
            if any(k in desc_lower for k in kws):
                cats[cat] = cats.get(cat, 0) + abs(t['amount'])
                matched = True
                break
        if not matched:
            cats['Outros'] = cats.get('Outros', 0) + abs(t['amount'])
    return sorted(cats.items(), key=lambda x: x[1], reverse=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Janela principal
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self._lang_key = 'pt'
        self.files: list = []
        self._last_original  = ''
        self._last_converted = ''
        self._font_size = tk.IntVar(value=10)
        self.configure(bg=BG)
        self.resizable(True, True)
        self._build_ui()
        self._center(1200, 780)

    def T(self, key, **kw):
        s = LANGS[self._lang_key].get(key, key)
        return s.format(**kw) if kw else s

    def _center(self, w, h):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        h = min(h, sh - 60)
        self.minsize(820, 580)
        self.geometry(f'{w}x{h}+{(sw-w)//2}+{(sh-h)//2}')

    def _fsz(self, delta=0):
        return self._font_size.get() + delta

    def _sf(self, delta=0, bold=False):
        return ('Helvetica', self._fsz(delta), 'bold' if bold else 'normal')

    def _mono(self, delta=0):
        return ('Courier New', self._fsz(delta))

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        tk.Frame(self, bg=ACCENT, height=3).pack(fill='x')

        # ── Cabeçalho
        hdr = tk.Frame(self, bg=BG, pady=8)
        hdr.pack(fill='x', padx=24)

        hdr_left = tk.Frame(hdr, bg=BG)
        hdr_left.pack(side='left', fill='x', expand=True)
        self.lbl_title = tk.Label(hdr_left, text=self.T('title'),
                                  font=self._sf(4, bold=True), fg=TEXT, bg=BG)
        self.lbl_title.pack(anchor='w')
        self.lbl_subtitle = tk.Label(hdr_left, text=self.T('subtitle'),
                                     font=self._sf(0), fg=SUBTEXT, bg=BG)
        self.lbl_subtitle.pack(anchor='w')

        # ── Seletor de idioma com bandeiras Canvas  [FIX #3]
        lang_frame = tk.Frame(hdr, bg=BG)
        lang_frame.pack(side='right', anchor='n', pady=4)
        self.lbl_lang = tk.Label(lang_frame, text=self.T('lang_label'),
                                 font=self._sf(0), fg=SUBTEXT, bg=BG)
        self.lbl_lang.pack(side='left', padx=(0, 6))
        self._lang_btns = {}
        for code, info in LANGS.items():
            b = FlagButton(lang_frame, code, info['name'],
                           command=lambda c=code: self._set_lang(c),
                           font_size=self._fsz())
            b.pack(side='left', padx=2)
            self._lang_btns[code] = b
        self._update_lang_buttons()

        tk.Frame(self, bg=BORDER, height=1).pack(fill='x', padx=24)

        # ── Área principal
        main = tk.Frame(self, bg=BG)
        main.pack(fill='both', expand=True, padx=24, pady=(8, 0))

        left = tk.Frame(main, bg=BG)
        left.pack(side='left', fill='both', expand=False, padx=(0, 12))
        left.config(width=400)
        left.pack_propagate(False)
        self._build_left(left)

        right = tk.Frame(main, bg=BG)
        right.pack(side='left', fill='both', expand=True)
        self._build_viewers(right)

        # ── Rodapé
        foot = tk.Frame(self, bg=BG)
        foot.pack(fill='x', padx=24, pady=(4, 12))

        prog_frame = tk.Frame(foot, bg=BG)
        prog_frame.pack(side='left', fill='x', expand=True, padx=(0, 12))
        self.progress = ttk.Progressbar(prog_frame, mode='determinate')
        self.progress.pack(fill='x', pady=(6, 0))

        self.btn_charts = Btn(foot, self.T('charts_btn'), INFO_BG, INFO_FG,
                              self._open_charts, bold=False, padx=14, pady=8,
                              font_size=self._fsz())
        self.btn_charts.pack(side='right', padx=(6, 0))

        self.btn_convert = Btn(foot, self.T('convert'), ACCENT, '#FFFFFF',
                               self._start_conversion, bold=True, padx=18, pady=8,
                               font_size=self._fsz())
        self.btn_convert.pack(side='right')

        self._log(self.T('ready'), 'muted')

    def _build_left(self, parent):
        # ── Filtros
        filt = tk.Frame(parent, bg=SURFACE, highlightthickness=1,
                        highlightbackground=BORDER)
        filt.pack(fill='x', pady=(0, 8))
        filt_inner = tk.Frame(filt, bg=SURFACE, padx=12, pady=8)
        filt_inner.pack(fill='x')

        self.lbl_filter = tk.Label(filt_inner, text=self.T('filter_label'),
                                   font=self._sf(0, bold=True), fg=TEXT, bg=SURFACE)
        self.lbl_filter.grid(row=0, column=0, sticky='w', pady=(0, 4))

        self.remover_rf = tk.BooleanVar(value=True)
        self.chk_rf = tk.Checkbutton(
            filt_inner, text=self.T('remover_rf'),
            variable=self.remover_rf,
            font=self._sf(0), fg=TEXT, bg=SURFACE,
            activebackground=SURFACE, selectcolor=SURFACE, cursor='hand2',
            command=self._atualizar_contadores
        )
        self.chk_rf.grid(row=1, column=0, sticky='w', padx=(10, 6))

        self.rf_badge = tk.Label(filt_inner, text='—',
                                 font=('Helvetica', self._fsz(-1)), fg=DANGER, bg=DANGER_L,
                                 padx=7, pady=2,
                                 highlightthickness=1, highlightbackground='#FECACA')
        self.rf_badge.grid(row=1, column=1, sticky='w')

        self.remover_sd = tk.BooleanVar(value=True)
        self.chk_sd = tk.Checkbutton(
            filt_inner, text=self.T('remover_sd'),
            variable=self.remover_sd,
            font=self._sf(0), fg=TEXT, bg=SURFACE,
            activebackground=SURFACE, selectcolor=SURFACE, cursor='hand2',
            command=self._atualizar_contadores
        )
        self.chk_sd.grid(row=2, column=0, sticky='w', padx=(10, 6), pady=(4, 0))

        self.sd_badge = tk.Label(filt_inner, text='—',
                                 font=('Helvetica', self._fsz(-1)), fg=INFO_FG, bg=INFO_BG,
                                 padx=7, pady=2,
                                 highlightthickness=1, highlightbackground=INFO_BD)
        self.sd_badge.grid(row=2, column=1, sticky='w', pady=(4, 0))

        # ── Controle de tamanho de fonte global  [FIX #2]
        font_frame = tk.Frame(parent, bg=SURFACE, highlightthickness=1,
                              highlightbackground=BORDER)
        font_frame.pack(fill='x', pady=(0, 8))
        font_inner = tk.Frame(font_frame, bg=SURFACE, padx=12, pady=7)
        font_inner.pack(fill='x')

        self.lbl_fontsize = tk.Label(font_inner, text=self.T('font_size'),
                                     font=self._sf(0, bold=True), fg=TEXT, bg=SURFACE)
        self.lbl_fontsize.pack(side='left', padx=(0, 8))

        self.btn_minus = tk.Button(font_inner, text='A−', font=('Helvetica', self._fsz(-1)),
                                   fg=SUBTEXT, bg=BORDER, relief='flat', bd=0,
                                   padx=8, pady=3, cursor='hand2',
                                   command=self._font_decrease)
        self.btn_minus.pack(side='left', padx=(0, 4))

        self.lbl_font_val = tk.Label(font_inner, textvariable=self._font_size,
                                     font=('Helvetica', self._fsz(), 'bold'),
                                     fg=ACCENT, bg=SURFACE, width=3, anchor='center')
        self.lbl_font_val.pack(side='left')

        self.btn_plus = tk.Button(font_inner, text='A+', font=('Helvetica', self._fsz(-1)),
                                  fg=SURFACE, bg=ACCENT, relief='flat', bd=0,
                                  padx=8, pady=3, cursor='hand2',
                                  command=self._font_increase)
        self.btn_plus.pack(side='left', padx=(4, 0))

        # ── Card de arquivos
        card = tk.Frame(parent, bg=SURFACE, highlightthickness=1,
                        highlightbackground=BORDER)
        card.pack(fill='both', expand=True, pady=(0, 8))

        card_top = tk.Frame(card, bg=SURFACE, pady=6)
        card_top.pack(fill='x', padx=14)
        self.lbl_files_title = tk.Label(card_top, text=self.T('files_title'),
                                        font=self._sf(0, bold=True), fg=TEXT, bg=SURFACE)
        self.lbl_files_title.pack(side='left')
        self.count_var = tk.StringVar(value=self.T('no_files'))
        self.lbl_count = tk.Label(card_top, textvariable=self.count_var,
                                  font=self._sf(0), fg=SUBTEXT, bg=SURFACE)
        self.lbl_count.pack(side='right')

        tk.Frame(card, bg=BORDER, height=1).pack(fill='x')

        lb_frame = tk.Frame(card, bg=SURFACE)
        lb_frame.pack(fill='both', expand=True, padx=14, pady=(6, 4))

        vsb = tk.Scrollbar(lb_frame, relief='flat', width=8,
                           bg=BORDER, troughcolor=SURFACE, activebackground=ACCENT)
        self.listbox = tk.Listbox(
            lb_frame, bg=SURFACE, fg=TEXT,
            selectbackground=LIST_SEL, selectforeground=LIST_TXT,
            font=self._sf(0), relief='flat', bd=0,
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=ACCENT, activestyle='none',
            yscrollcommand=vsb.set
        )
        self.listbox.bind('<<ListboxSelect>>', self._on_file_select)
        vsb.config(command=self.listbox.yview)
        vsb.pack(side='right', fill='y')
        self.listbox.pack(fill='both', expand=True)

        self._ph = tk.Label(lb_frame, text=self.T('select_hint'),
                            font=self._sf(0), fg='#B0BEC5', bg=SURFACE)
        self._ph.place(relx=0.5, rely=0.5, anchor='center')

        tk.Frame(card, bg=BORDER, height=1).pack(fill='x')
        btn_row = tk.Frame(card, bg=SURFACE, pady=6)
        btn_row.pack(fill='x', padx=14)

        self.btn_add    = Btn(btn_row, self.T('add'),    ACCENT,   '#FFFFFF', self._add_files,
                              bold=True, font_size=self._fsz())
        self.btn_remove = Btn(btn_row, self.T('remove'), DANGER_L, DANGER,   self._remove_selected,
                              font_size=self._fsz())
        self.btn_clear  = Btn(btn_row, self.T('clear'),  BORDER,   SUBTEXT,  self._clear_list,
                              font_size=self._fsz())
        self.btn_add.pack(side='left', padx=(0, 6))
        self.btn_remove.pack(side='left', padx=(0, 6))
        self.btn_clear.pack(side='left')

        # ── Log
        log_card = tk.Frame(parent, bg=SURFACE,
                            highlightthickness=1, highlightbackground=BORDER)
        log_card.pack(fill='x')

        lsb = tk.Scrollbar(log_card, relief='flat', width=8,
                           bg=BORDER, troughcolor=SURFACE, activebackground=ACCENT)
        self.log_box = tk.Text(
            log_card, height=4, bg=SURFACE, fg=SUBTEXT,
            font=('Courier New', self._fsz(-1)), relief='flat', bd=0,
            highlightthickness=0, yscrollcommand=lsb.set,
            state='disabled', wrap='word', padx=10, pady=6
        )
        lsb.config(command=self.log_box.yview)
        lsb.pack(side='right', fill='y')
        self.log_box.pack(fill='x')
        self.log_box.tag_config('ok',    foreground=SUCCESS)
        self.log_box.tag_config('err',   foreground=DANGER)
        self.log_box.tag_config('info',  foreground=ACCENT)
        self.log_box.tag_config('muted', foreground=SUBTEXT)

    def _build_viewers(self, parent):
        viewer_frame = tk.Frame(parent, bg=BG)
        viewer_frame.pack(fill='both', expand=True)

        # ── Visualizador Original
        left_v = tk.Frame(viewer_frame, bg=BG)
        left_v.pack(side='left', fill='both', expand=True, padx=(0, 6))

        self.lbl_orig = tk.Label(left_v, text=self.T('viewer_orig'),
                                 font=self._sf(0, bold=True), fg=VIEWER_ORIG_HDR, bg=BG)
        self.lbl_orig.pack(anchor='w', pady=(0, 4))

        orig_frame = tk.Frame(left_v, bg=VIEWER_BG,
                              highlightthickness=1, highlightbackground=VIEWER_BORDER_ORIG)
        orig_frame.pack(fill='both', expand=True)

        orig_vsb = tk.Scrollbar(orig_frame, relief='flat', width=8, bg=BORDER)
        orig_hsb = tk.Scrollbar(orig_frame, orient='horizontal', relief='flat',
                                width=8, bg=BORDER)
        self.txt_orig = tk.Text(
            orig_frame, bg=VIEWER_BG, fg=VIEWER_FG,
            font=self._mono(), relief='flat', bd=0,
            highlightthickness=0, state='disabled',
            wrap='none', padx=10, pady=8,
            yscrollcommand=orig_vsb.set,
            xscrollcommand=orig_hsb.set,
        )
        orig_vsb.config(command=self.txt_orig.yview)
        orig_hsb.config(command=self.txt_orig.xview)
        orig_hsb.pack(side='bottom', fill='x')
        orig_vsb.pack(side='right', fill='y')
        self.txt_orig.pack(fill='both', expand=True)
        self._setup_viewer_tags(self.txt_orig)
        self._set_viewer_friendly(self.txt_orig, '')

        # ── Visualizador Convertido
        right_v = tk.Frame(viewer_frame, bg=BG)
        right_v.pack(side='left', fill='both', expand=True)

        self.lbl_conv = tk.Label(right_v, text=self.T('viewer_conv'),
                                 font=self._sf(0, bold=True), fg=VIEWER_CONV_HDR, bg=BG)
        self.lbl_conv.pack(anchor='w', pady=(0, 4))

        conv_frame = tk.Frame(right_v, bg=VIEWER_BG,
                              highlightthickness=1, highlightbackground=VIEWER_BORDER_CONV)
        conv_frame.pack(fill='both', expand=True)

        conv_vsb = tk.Scrollbar(conv_frame, relief='flat', width=8, bg=BORDER)
        conv_hsb = tk.Scrollbar(conv_frame, orient='horizontal', relief='flat',
                                width=8, bg=BORDER)
        self.txt_conv = tk.Text(
            conv_frame, bg=VIEWER_BG, fg=VIEWER_FG,
            font=self._mono(), relief='flat', bd=0,
            highlightthickness=0, state='disabled',
            wrap='none', padx=10, pady=8,
            yscrollcommand=conv_vsb.set,
            xscrollcommand=conv_hsb.set,
        )
        conv_vsb.config(command=self.txt_conv.yview)
        conv_hsb.config(command=self.txt_conv.xview)
        conv_hsb.pack(side='bottom', fill='x')
        conv_vsb.pack(side='right', fill='y')
        self.txt_conv.pack(fill='both', expand=True)
        self._setup_viewer_tags(self.txt_conv)
        self._set_viewer_friendly(self.txt_conv, '')

    def _setup_viewer_tags(self, widget):
        fsz = self._font_size.get()
        widget.tag_config('header',   font=('Helvetica', fsz+1, 'bold'), foreground='#1E3A5F', background='#E8F0FE')
        widget.tag_config('info_key', font=('Helvetica', fsz, 'bold'),   foreground=SUBTEXT)
        widget.tag_config('info_val', font=('Helvetica', fsz),            foreground=TEXT)
        widget.tag_config('sep',      foreground=BORDER)
        widget.tag_config('col_hdr',  font=('Helvetica', fsz, 'bold'),    foreground=SURFACE, background='#334155')
        widget.tag_config('row_in',   background=ROW_IN,  foreground='#065F46')
        widget.tag_config('row_out',  background=ROW_OUT, foreground='#991B1B')
        widget.tag_config('row_even', background=ROW_EVEN, foreground=TEXT)
        widget.tag_config('row_odd',  background=ROW_ODD,  foreground=TEXT)
        widget.tag_config('amount_in',  font=('Courier New', fsz, 'bold'), foreground=SUCCESS, background=ROW_IN)
        widget.tag_config('amount_out', font=('Courier New', fsz, 'bold'), foreground=DANGER,  background=ROW_OUT)
        widget.tag_config('diff_add', background=DIFF_ADDED,   foreground=DIFF_ADDED_FG)
        widget.tag_config('diff_rem', background=DIFF_REMOVED,  foreground=DIFF_REMOVED_FG)
        widget.tag_config('diff_chg', background=DIFF_CHANGED,  foreground=DIFF_CHANGED_FG)
        widget.tag_config('hint',     foreground='#94A3B8', font=('Helvetica', fsz))

    def _set_viewer_friendly(self, widget, content, diff_fitids=None):
        widget.config(state='normal')
        widget.delete('1.0', 'end')

        if not content:
            widget.insert('end', self.T('viewer_hint'), 'hint')
            widget.config(state='disabled')
            return

        txns = parse_ofx_transactions(content)
        header_info = parse_ofx_header(content)

        fsz = self._font_size.get()
        self._setup_viewer_tags(widget)
        widget.config(font=self._mono())

        banco   = header_info.get('bank', 'Banco')
        conta   = header_info.get('account', '—')
        agencia = header_info.get('branch', '—')
        periodo = f"{header_info.get('dtstart','?')} → {header_info.get('dtend','?')}"
        saldo   = header_info.get('balance', '—')
        moeda   = header_info.get('currency', 'BRL')

        widget.insert('end', f"  {'─'*56}\n", 'sep')
        widget.insert('end', f"  🏦  {banco}   │  Conta: {conta}   │  Agência: {agencia}\n", 'header')
        widget.insert('end', f"  {'─'*56}\n", 'sep')
        widget.insert('end', '  ')
        widget.insert('end', 'Período: ', 'info_key')
        widget.insert('end', periodo, 'info_val')
        widget.insert('end', '   │   ')
        widget.insert('end', 'Saldo: ', 'info_key')
        widget.insert('end', f'{saldo}', 'info_val')
        widget.insert('end', f'   ({moeda})\n')
        widget.insert('end', f"  {'─'*56}\n\n", 'sep')

        if not txns:
            widget.insert('end', '  (nenhuma transação encontrada)\n', 'hint')
            widget.config(state='disabled')
            return

        W_DATE = 12
        W_DESC = 38
        W_TYPE = 18
        W_AMT  = 14
        SEP_LEN = W_DATE + W_DESC + W_TYPE + W_AMT + 8

        header_line = (
            f"  {'Data':<{W_DATE}}  {'Descrição':<{W_DESC}}  "
            f"{'Tipo':<{W_TYPE}}  {'Valor (R$)':>{W_AMT}}\n"
        )
        widget.insert('end', header_line, 'col_hdr')
        widget.insert('end', f"  {'─'*SEP_LEN}\n", 'sep')

        for i, t in enumerate(txns):
            fitid  = t['fitid']
            amount = t['amount']
            is_in  = amount >= 0

            diff_tag = None
            if diff_fitids and fitid in diff_fitids:
                kind = diff_fitids[fitid]
                diff_tag = 'diff_add' if kind == 'add' else ('diff_rem' if kind == 'rem' else 'diff_chg')

            row_tag = 'row_in' if is_in else 'row_out'
            if diff_tag:
                row_tag = diff_tag

            desc     = t['desc'][:W_DESC]
            tipo     = _tipo_legivel(t['type'], t['desc'])[:W_TYPE]
            amt_str  = f"{'+ ' if is_in else '- '}R$ {abs(amount):>10,.2f}".replace(',','X').replace('.',',').replace('X','.')

            line = (
                f"  {t['date']:<{W_DATE}}  {desc:<{W_DESC}}  "
                f"{tipo:<{W_TYPE}}  {amt_str:>{W_AMT}}\n"
            )
            if diff_tag == 'diff_add':
                line = '✚ ' + line[2:]
            elif diff_tag == 'diff_rem':
                line = '✖ ' + line[2:]
            elif diff_tag == 'diff_chg':
                line = '~ ' + line[2:]

            widget.insert('end', line, row_tag)

        total_in  = sum(t['amount'] for t in txns if t['amount'] > 0)
        total_out = sum(t['amount'] for t in txns if t['amount'] < 0)
        widget.insert('end', f"\n  {'─'*SEP_LEN}\n", 'sep')
        widget.insert('end', f"  {'Transações:':<{W_DATE+W_DESC+W_TYPE+4}}  {len(txns):>{W_AMT}}\n", 'info_key')

        in_str  = f"+ R$ {total_in:>10,.2f}".replace(',','X').replace('.',',').replace('X','.')
        out_str = f"- R$ {abs(total_out):>10,.2f}".replace(',','X').replace('.',',').replace('X','.')
        widget.insert('end', f"  {'Total entradas:':<{W_DATE+W_DESC+W_TYPE+4}}  {in_str:>{W_AMT}}\n", 'row_in')
        widget.insert('end', f"  {'Total saídas:':<{W_DATE+W_DESC+W_TYPE+4}}  {out_str:>{W_AMT}}\n", 'row_out')

        widget.config(state='disabled')

    def _load_original(self, path):
        content = read_file(path)
        if content:
            self._last_original = content
            self._set_viewer_friendly(self.txt_orig, content)
        else:
            self.txt_orig.config(state='normal')
            self.txt_orig.delete('1.0', 'end')
            self.txt_orig.insert('end', '(erro ao ler arquivo)', 'hint')
            self.txt_orig.config(state='disabled')

    def _compute_diff(self, orig_content, conv_content):
        orig_txns = {t['fitid']: t for t in parse_ofx_transactions(orig_content)}
        conv_txns = {t['fitid']: t for t in parse_ofx_transactions(conv_content)}
        diff = {}
        for fitid in conv_txns:
            if fitid not in orig_txns:
                diff[fitid] = 'add'
            elif conv_txns[fitid]['desc'] != orig_txns[fitid]['desc']:
                diff[fitid] = 'chg'
        for fitid in orig_txns:
            if fitid not in conv_txns:
                diff[fitid] = 'rem'
        return diff

    # ── Idioma ────────────────────────────────────────────────────────────────

    def _set_lang(self, code):
        self._lang_key = code
        self._refresh_texts()
        self._update_lang_buttons()

    def _update_lang_buttons(self):
        for code, btn in self._lang_btns.items():
            btn.set_active(code == self._lang_key)

    def _refresh_texts(self):
        self.title(self.T('title'))
        self.lbl_title.config(text=self.T('title'))
        self.lbl_subtitle.config(text=self.T('subtitle'))
        self.lbl_lang.config(text=self.T('lang_label'))
        self.lbl_filter.config(text=self.T('filter_label'))
        self.chk_rf.config(text=self.T('remover_rf'))
        self.chk_sd.config(text=self.T('remover_sd'))
        self.lbl_files_title.config(text=self.T('files_title'))
        self.lbl_fontsize.config(text=self.T('font_size'))
        self.btn_charts.config(text=self.T('charts_btn'))
        n = len(self.files)
        self.count_var.set(self.T('n_files', n=n) if n else self.T('no_files'))
        self.btn_add.config(text=self.T('add'))
        self.btn_remove.config(text=self.T('remove'))
        self.btn_clear.config(text=self.T('clear'))
        self.btn_convert.config(text=self.T('convert'))
        self.lbl_orig.config(text=self.T('viewer_orig'))
        self.lbl_conv.config(text=self.T('viewer_conv'))
        self._atualizar_contadores()

    # ── Font size GLOBAL  [FIX #2] ────────────────────────────────────────────

    def _font_increase(self):
        if self._font_size.get() < 20:
            self._font_size.set(self._font_size.get() + 1)
            self._apply_font_size()

    def _font_decrease(self):
        if self._font_size.get() > 7:
            self._font_size.set(self._font_size.get() - 1)
            self._apply_font_size()

    def _apply_font_size(self):
        """Aplica tamanho de fonte a TODOS os widgets da janela."""
        fsz = self._font_size.get()

        # Labels / cabeçalho
        self.lbl_title.config(font=('Helvetica', fsz+4, 'bold'))
        self.lbl_subtitle.config(font=('Helvetica', fsz))
        self.lbl_lang.config(font=('Helvetica', fsz))
        self.lbl_filter.config(font=('Helvetica', fsz, 'bold'))
        self.lbl_fontsize.config(font=('Helvetica', fsz, 'bold'))
        self.lbl_font_val.config(font=('Helvetica', fsz, 'bold'))
        self.lbl_files_title.config(font=('Helvetica', fsz, 'bold'))
        self.lbl_count.config(font=('Helvetica', fsz))
        self.lbl_orig.config(font=('Helvetica', fsz, 'bold'))
        self.lbl_conv.config(font=('Helvetica', fsz, 'bold'))

        # Checkboxes
        self.chk_rf.config(font=('Helvetica', fsz))
        self.chk_sd.config(font=('Helvetica', fsz))
        self.rf_badge.config(font=('Helvetica', max(7, fsz-1)))
        self.sd_badge.config(font=('Helvetica', max(7, fsz-1)))

        # Botões A± 
        self.btn_minus.config(font=('Helvetica', max(7, fsz-1)))
        self.btn_plus.config(font=('Helvetica', max(7, fsz-1)))

        # Botões principais
        for btn in [self.btn_add, self.btn_remove, self.btn_clear,
                    self.btn_convert, self.btn_charts]:
            btn.update_font(fsz)

        # Bandeiras
        for btn in self._lang_btns.values():
            btn.update_font(fsz)

        # Listbox
        self.listbox.config(font=('Helvetica', fsz))
        self._ph.config(font=('Helvetica', fsz))

        # Log
        self.log_box.config(font=('Courier New', max(7, fsz-1)))

        # Viewers — reaplica tags e reexibe
        for widget in [self.txt_orig, self.txt_conv]:
            widget.config(font=('Courier New', fsz))
            self._setup_viewer_tags(widget)

        if self._last_original:
            self._set_viewer_friendly(self.txt_orig, self._last_original)
        if self._last_converted:
            diff = self._compute_diff(self._last_original, self._last_converted) \
                   if self._last_original else {}
            self._set_viewer_friendly(self.txt_conv, self._last_converted, diff)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _update_ui(self):
        n = len(self.files)
        self.count_var.set(self.T('n_files', n=n) if n else self.T('no_files'))
        if n:
            self._ph.place_forget()
        else:
            self._ph.place(relx=0.5, rely=0.5, anchor='center')
        self._atualizar_contadores()

    def _atualizar_contadores(self):
        if not self.files:
            self.rf_badge.config(text='—')
            self.sd_badge.config(text='—')
            return
        total_rf = total_sd = 0
        for p in self.files:
            rf, sd = analisar_arquivo(p)
            total_rf += rf
            total_sd += sd
        found = self.T('found')
        self.rf_badge.config(text=f'{total_rf} {found}')
        self.sd_badge.config(text=f'{total_sd} {found}')

    def _log(self, msg, tag='muted'):
        self.log_box.config(state='normal')
        self.log_box.insert('end', msg + '\n', tag)
        self.log_box.see('end')
        self.log_box.config(state='disabled')

    # ── Handlers ──────────────────────────────────────────────────────────────

    def _on_file_select(self, event):
        """Carrega e exibe arquivo original ao selecionar na lista."""  # [FIX #1]
        sel = self.listbox.curselection()
        if sel:
            path = self.files[sel[0]]
            self._load_original(path)
            # Se não há arquivo convertido ainda, mostrar dica no viewer direito
            if not self._last_converted:
                self.txt_conv.config(state='normal')
                self.txt_conv.delete('1.0', 'end')
                self.txt_conv.insert('end', self.T('viewer_empty'), 'hint')
                self.txt_conv.config(state='disabled')

    def _add_files(self):
        # Abre na pasta do próprio script; sem mostrar arquivos ocultos
        pasta_padrao = Path(__file__).parent
        paths = filedialog.askopenfilenames(
            title='Selecionar arquivos OFX',
            initialdir=str(pasta_padrao),
            filetypes=[('Arquivos OFX', '*.ofx *.OFX'), ('Todos os arquivos', '*.*')]
        )
        added = 0
        first_new = None
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                self.listbox.insert('end', '  ' + Path(p).name)
                if first_new is None:
                    first_new = len(self.files) - 1
                added += 1
        self._update_ui()
        if added:
            self._log(self.T('added', n=added), 'info')
            # [FIX #1] Auto-selecionar e carregar o primeiro arquivo adicionado
            if first_new is not None:
                self.listbox.selection_clear(0, 'end')
                self.listbox.selection_set(first_new)
                self.listbox.see(first_new)
                self._load_original(self.files[first_new])
                # Limpa o viewer convertido ao carregar novo arquivo
                self._last_converted = ''
                self.txt_conv.config(state='normal')
                self.txt_conv.delete('1.0', 'end')
                self.txt_conv.insert('end', self.T('viewer_empty'), 'hint')
                self.txt_conv.config(state='disabled')

    def _remove_selected(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)
            self.files.pop(i)
        self._last_original  = ''
        self._last_converted = ''
        self._set_viewer_friendly(self.txt_orig, '')
        self._set_viewer_friendly(self.txt_conv, '')
        self._update_ui()

    def _clear_list(self):
        self.listbox.delete(0, 'end')
        self.files.clear()
        self._last_original  = ''
        self._last_converted = ''
        self._set_viewer_friendly(self.txt_orig, '')
        self._set_viewer_friendly(self.txt_conv, '')
        self._update_ui()
        self._log(self.T('list_cleared'), 'muted')

    def _start_conversion(self):
        if not self.files:
            messagebox.showwarning('Atenção', self.T('warn_no_files'))
            return
        self.btn_convert.config(state='disabled', bg=_hover(ACCENT, 40))
        threading.Thread(target=self._run_conversion, daemon=True).start()

    def _run_conversion(self):
        remover_rf = self.remover_rf.get()
        remover_sd = self.remover_sd.get()
        total      = len(self.files)
        self.progress.config(maximum=total, value=0)
        self._log(self.T('converting', n=total), 'info')

        ok_count = 0
        tot_proc = 0
        tot_rf   = 0
        tot_sd   = 0
        last_converted_content = ''

        for i, path in enumerate(self.files):
            self._log(f'  {Path(path).name}', 'muted')
            success, out_path, msg, n, rem_rf, rem_sd, converted = \
                convert_ofx(path, remover_rf, remover_sd)
            if success:
                detalhe = f'{n} {self.T("transactions")}'
                extras = []
                if rem_rf: extras.append(self.T('rf_removed', n=rem_rf))
                if rem_sd: extras.append(self.T('sd_removed', n=rem_sd))
                if extras:
                    detalhe += '  |  ' + ',  '.join(extras)
                self._log(self.T('ok_line', detail=detalhe, name=Path(out_path).name), 'ok')
                ok_count += 1
                tot_proc += n
                tot_rf   += rem_rf
                tot_sd   += rem_sd
                last_converted_content = converted
            else:
                self._log(self.T('err_line', msg=msg), 'err')

            self.progress['value'] = i + 1
            self.update_idletasks()

        if last_converted_content:
            self._last_converted = last_converted_content
            diff = self._compute_diff(self._last_original, last_converted_content) \
                   if self._last_original else {}
            self.after(0, lambda c=last_converted_content, d=diff:
                       self._set_viewer_friendly(self.txt_conv, c, d))

        resumo = self.T('summary', ok=ok_count, total=total, proc=tot_proc)
        if tot_rf: resumo += f', {self.T("rf_removed", n=tot_rf)}'
        if tot_sd: resumo += f', {self.T("sd_removed", n=tot_sd)}'
        self._log(resumo, 'info')
        self.btn_convert.config(state='normal', bg=ACCENT)

        if ok_count:
            info = self.T('done_body', ok=ok_count, total=total, proc=tot_proc)
            if tot_rf: info += self.T('done_rf', n=tot_rf)
            if tot_sd: info += self.T('done_sd', n=tot_sd)
            info += self.T('done_path')
            messagebox.showinfo(self.T('done_title'), info)

    def _open_charts(self):
        """Abre janela de gráficos com escolha de fonte (original/convertido)."""  # [FIX #4]
        if not self._last_original and not self._last_converted:
            messagebox.showinfo('Info', self.T('no_data_charts'))
            return
        win = ChartsWindow(self,
                           orig_content=self._last_original,
                           conv_content=self._last_converted,
                           lang_key=self._lang_key)
        win.grab_set()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helpers visuais
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _tipo_legivel(trntype, desc=''):
    desc_lower = desc.lower()
    if 'pix' in desc_lower:
        if 'recebido' in desc_lower or 'received' in desc_lower:
            return 'PIX Recebido'
        return 'PIX Enviado'
    if 'ted' in desc_lower:     return 'TED'
    if 'compra' in desc_lower or 'cartao' in desc_lower.replace('ã', 'a'): return 'Compra Cartão'
    if 'pagamento' in desc_lower or 'pagto' in desc_lower: return 'Pagamento'
    if 'boleto' in desc_lower:  return 'Boleto'
    if 'transfer' in desc_lower: return 'Transferência'
    if 'proventos' in desc_lower: return 'Proventos'
    tipos = {
        'CREDIT': 'Crédito', 'DEBIT': 'Débito', 'INT': 'Juros',
        'DIV': 'Dividendo', 'FEE': 'Tarifa', 'SRVCHG': 'Serviço',
        'DEP': 'Depósito', 'ATM': 'Caixa eletrônico', 'POS': 'Ponto de venda',
        'XFER': 'Transferência', 'CHECK': 'Cheque', 'PAYMENT': 'Pagamento',
        'CASH': 'Dinheiro', 'DIRECTDEP': 'Depósito direto',
        'DIRECTDEBIT': 'Débito direto', 'REPEATPMT': 'Pagamento recorrente',
        'OTHER': 'Outros',
    }
    return tipos.get(trntype.upper() if trntype else '', trntype or 'Outros')


if __name__ == '__main__':
    app = App()
    app.mainloop()
