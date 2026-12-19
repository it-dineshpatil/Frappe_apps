import frappe
from frappe.utils import now_datetime
from fpdf import FPDF
import xml.etree.ElementTree as ET
from decimal import Decimal, getcontext
import re
from datetime import date, datetime
import qrcode
import io
import os
import uuid
import requests
import tempfile
import decimal
from hns_common.hns_common.doctype.hns_layout_log.hns_layout_log import make_layout_log

getcontext().prec = 30

class ReportPDF(FPDF):
    def setup(self, renderer):
        self.renderer = renderer
        self.alias_nb_pages('{totalPages}')

    def header(self):
        if self.page_no() == 1:
            return
        
        self.renderer.running_y = self.renderer.margin_top
        
        record = self.renderer.data[0] if self.renderer.data else {}
        self.renderer.render_band_list(self.renderer.bands.get('pageHeader', []), record, is_header_footer=True)
        self.renderer.render_band_list(self.renderer.bands.get('columnHeader', []), record, is_header_footer=True)

    def footer(self):
        if self.renderer.is_last_page_rendering:
            return
            
        record = self.renderer.data[-1] if self.renderer.data else {}
        footer_bands = self.renderer.bands.get('pageFooter', [])
        if footer_bands:
            footer_height = sum(self.renderer.calculate_band_height(band, record)[0] for band in footer_bands)
            
            self.renderer.running_y = self.h - self.b_margin - footer_height
            self.renderer.render_band_list(footer_bands, record, is_header_footer=True)

class JasperReportRenderer_v2:
    debugInPdf = True
    
    def __init__(self, jrxml_filename, output_filename, sql_query, parameters=None):
        # self.jrxml_file = frappe.get_app_path("jasper_reports", "public", "jasper_reports", jrxml_filename)      
        
        # Start Ashish Rathod
        public_path = frappe.get_site_path("public", jrxml_filename.strip("/"))
        private_path = frappe.get_site_path(jrxml_filename.strip("/"))
        
        if os.path.exists(public_path):
            self.jrxml_file = public_path
        elif os.path.exists(private_path):
            self.jrxml_file = private_path
        else:
            frappe.throw(f"The file '{jrxml_filename}' was not found in either public or private directories.")
        self.filecontent = ""
        self.pdf_file_save = True
        self.docname = None
        # End Ashish Rathod
        
        self.output_file = frappe.get_site_path("public", "files", output_filename)        
        self.sql_query = sql_query
        self.fonts_path = frappe.get_app_path("hns_common_report", "public", "fonts")
        
        self.parameters = parameters or {}
        if 'CurrentUser' not in self.parameters:
            self.parameters['CurrentUser'] = frappe.session.user
        self.data = []
        self.pdf = None
        self.fields, self.variables, self.groups, self.styles = [], {}, {}, {}
        self.bands = {
            "title": [], "pageHeader": [], "columnHeader": [], "detail": [], 
            "summary": [], "pageFooter": [], "lastPageFooter": [],
            "groupHeader": {}, "groupFooter": {}
        }
        self.page_width, self.page_height = 595, 842
        self.margin_left, self.margin_right, self.margin_top, self.margin_bottom = 20, 20, 20, 20
        self.record_number = 0
        # self.ns = {'jr': 'http://jasperreports.sourceforge.net/jasperreports'}
        self.ns = {
            'jr': 'http://jasperreports.sourceforge.net/jasperreports',
            'c': 'http://jasperreports.sourceforge.net/jasperreports/components'
        }

        self.temp_files = []
        self.is_last_page_rendering = False
        self.running_y = 0

    def printInPdf(self, text, x=None, y=None, w=150, h=4):
        """
        Agar debugInPdf=True hai to PDF par debug text ka ek box print karta hai.
        Yeh function ab alag-alag color models (DeviceGray, DeviceRGB) ko handle karta hai.
        """
        if not self.debugInPdf:
            return

        current_font_family = self.pdf.font_family
        current_font_style = self.pdf.font_style
        current_font_size = self.pdf.font_size_pt
        current_text_color = self.pdf.text_color
        current_fill_color = self.pdf.fill_color
        current_draw_color = self.pdf.draw_color 
        
        self.pdf.set_font("SansSerif", size=6)
        self.pdf.set_text_color(255, 0, 0)      
        self.pdf.set_fill_color(255, 255, 204)
        self.pdf.set_draw_color(150, 150, 150)  
        
        debug_x = x if x is not None else self.margin_left
        debug_y = y if y is not None else self.pdf.get_y()
        self.pdf.set_xy(debug_x, debug_y)
        
        self.pdf.multi_cell(w, h, str(text), border=1, fill=True, align='L')
        
        self.pdf.set_font(current_font_family, style=current_font_style, size=current_font_size)
        
        if hasattr(current_text_color, 'r'):
            self.pdf.set_text_color(current_text_color.r, current_text_color.g, current_text_color.b)
        else: 
            self.pdf.set_text_color(current_text_color.g)

        if hasattr(current_fill_color, 'r'):
            self.pdf.set_fill_color(current_fill_color.r, current_fill_color.g, current_fill_color.b)
        else:
            self.pdf.set_fill_color(current_fill_color.g)

        if hasattr(current_draw_color, 'r'):
            self.pdf.set_draw_color(current_draw_color.r, current_draw_color.g, current_draw_color.b)
        else:
            self.pdf.set_draw_color(current_draw_color.g)

    def fetch_data(self):
        try:
            query = self.sql_query or self.bands.get('queryString')
            if query:
                query = self.replace_parameters(query)                
            if self.docname:
                self.data = frappe.db.sql(query, (self.docname), as_dict=True)
            else:
                self.data = frappe.db.sql(query, as_dict=True)
                
            if not self.data:
                self.data = [{}]
        except Exception as e:
            frappe.log_error(f"Error executing SQL query: {query}\n{e}", "JasperReportRenderer")
            frappe.throw(f"Database query failed: {str(e)}")

    def replace_parameters(self, query):
        for param_name, param_value in self.parameters.items():
            query = query.replace(f"$P{{{param_name}}}", str(param_value))
        return query

    def parse_jrxml(self):
        tree = ET.parse(self.jrxml_file)
        root = tree.getroot()
        self.page_width = float(root.get("pageWidth", 595))
        self.page_height = float(root.get("pageHeight", 842))
        self.margin_left = float(root.get("leftMargin", 20))
        self.margin_right = float(root.get("rightMargin", 20))
        self.margin_top = float(root.get("topMargin", 20))
        self.margin_bottom = float(root.get("bottomMargin", 20))

        qs_node = root.find("jr:queryString", self.ns)
        if qs_node is not None and qs_node.text:
            self.bands['queryString'] = qs_node.text.strip()

        for param in root.findall("jr:parameter", self.ns):
            name = param.get("name")
            default_expr = param.findtext("jr:defaultValueExpression", "", self.ns)
            if name not in self.parameters:
                self.parameters[name] = self.evaluate_expression(default_expr, {})
            elif name == 'CurrentUser' and not self.parameters[name]:
                self.parameters[name] = frappe.session.user

        for field in root.findall("jr:field", self.ns):
            self.fields.append(field.get("name"))

        for style in root.findall("jr:style", self.ns):
            name = style.get("name")
            parent_style_name = style.get("style")
            base_style = self.styles.get(parent_style_name, {}).copy()
            
            base_style.update({
                "fontName": style.get("fontName", base_style.get("fontName", "SansSerif")),
                "fontSize": float(style.get("fontSize", base_style.get("fontSize", 10))),
                "isBold": style.get("isBold") == "true" if style.get("isBold") is not None else base_style.get("isBold", False),
                "isItalic": style.get("isItalic") == "true" if style.get("isItalic") is not None else base_style.get("isItalic", False),
                "isUnderline": style.get("isUnderline") == "true" if style.get("isUnderline") is not None else base_style.get("isUnderline", False),
                "hTextAlign": style.get("hTextAlign", base_style.get("hTextAlign", "Left")).upper(),
                "vTextAlign": style.get("vTextAlign", base_style.get("vTextAlign", "Top")).upper(),
                "forecolor": style.get("forecolor", base_style.get("forecolor")),
                "backcolor": style.get("backcolor", base_style.get("backcolor")),
                "mode": style.get("mode", base_style.get("mode")),
                "box": self.parse_box(style.find("jr:box", self.ns)) if style.find("jr:box", self.ns) is not None else base_style.get("box")
            })
            self.styles[name] = base_style


        for var in root.findall("jr:variable", self.ns):
            name = var.get("name")
            calculation_type = var.get("calculation", "Nothing")
            self.variables[name] = {
                "expression": var.findtext("jr:variableExpression", "", self.ns),
                "calculation": calculation_type,
                "resetType": var.get("resetType", "Report"),
                "resetGroup": var.get("resetGroup"),
                "value": 0 if calculation_type in ["Count", "Sum"] else None
            }

        for group in root.findall("jr:group", self.ns):
            name = group.get("name")
            self.groups[name] = {"expression": group.findtext("jr:groupExpression", "", self.ns), "current_value": None}

        for band_name in self.bands:
            if band_name in ["groupHeader", "groupFooter"]:
                continue
            band_container = root.find(f"jr:{band_name}", self.ns)
            if band_container:
                for band_element in band_container.findall("jr:band", self.ns):
                    self.parse_band(band_element, self.bands[band_name])

        for group_name in self.groups:
            self.bands["groupHeader"][group_name] = []
            self.bands["groupFooter"][group_name] = []
            group_node = root.find(f"jr:group[@name='{group_name}']", self.ns)
            if group_node:
                for band_type in ["groupHeader", "groupFooter"]:
                    band_container = group_node.find(f"jr:{band_type}/jr:band", self.ns)
                    if band_container:
                        self.parse_band(band_container, self.bands[band_type][group_name])

    def parse_box(self, box_element):
        if box_element is None:
            return None
        return {
            "topPadding": float(box_element.get("topPadding", 0)),
            "leftPadding": float(box_element.get("leftPadding", 0)),
            "bottomPadding": float(box_element.get("bottomPadding", 0)),
            "rightPadding": float(box_element.get("rightPadding", 0)),
            "pen": {
                "lineWidth": float(box_element.find("jr:pen", self.ns).get("lineWidth", 0)) if box_element.find("jr:pen", self.ns) is not None else 0,
                "lineColor": box_element.find("jr:pen", self.ns).get("lineColor") if box_element.find("jr:pen", self.ns) is not None else None
            }
        }

    def parse_band(self, band_element, target_list):
        band_data = {'height': float(band_element.get("height", 20)), 'elements': []}
        for element in band_element:
            tag = element.tag.split('}')[-1]
            if tag in ['staticText', 'textField', 'image', 'line', 'rectangle', 'subreport','componentElement']:
                parsed = self.parse_element(element, tag)
                if parsed:
                    band_data['elements'].append(parsed)
        target_list.append(band_data)
        

    def parse_element(self, element, el_type):
        props = {'type': el_type}
        report_el = element.find("jr:reportElement", self.ns)
        props.update(report_el.attrib)
        props['x'] = float(props.get('x', 0))
        props['y'] = float(props.get('y', 0))
        props['width'] = float(props.get('width', 100))
        props['height'] = float(props.get('height', 20))
        props['style'] = props.get('style')
        props['evaluationTime'] = props.get('evaluationTime', 'Now')
        props['mode'] = report_el.get('mode')
        props['forecolor'] = report_el.get('forecolor')
        props['backcolor'] = report_el.get('backcolor')
        props['stretchType'] = report_el.get('stretchType')
        props['elementGroup'] = report_el.get('elementGroup')
        props['textAdjust'] = element.get('textAdjust')

        text_el = element.find("jr:textElement", self.ns)
        if text_el is not None:
            props['hAlign'] = text_el.get("textAlignment", "Left").upper()
            props['vAlign'] = text_el.get("verticalAlignment", "Top").upper()
            font_el = text_el.find("jr:font", self.ns)
            if font_el is not None:
                props['fontName'] = font_el.get("fontName", "DejaVuSans")
                props['fontSize'] = float(font_el.get("size", 10))
                props['isBold'] = font_el.get("isBold") == "true"
                props['isItalic'] = font_el.get("isItalic") == "true"
                props['isUnderline'] = font_el.get("isUnderline") == "true"

        box_el = element.find("jr:box", self.ns)
        if box_el is not None:
            props['box'] = self.parse_box(box_el)

        if el_type == 'staticText':
            props['text'] = element.findtext("jr:text", "", self.ns)
        elif el_type == 'textField':
            props['expression'] = element.findtext("jr:textFieldExpression", "", self.ns)
            props['pattern'] = element.get("pattern", "")
        elif el_type == 'image':
            props['expression'] = element.findtext("jr:imageExpression", "", self.ns)
        elif el_type == 'subreport':
            props['expression'] = element.findtext("jr:subreportExpression", "", self.ns)
        elif el_type == 'componentElement':
            # Use the 'c' namespace for components
            qr_code_el = element.find('.//c:QRCode', self.ns)
            if qr_code_el is not None:
                props['type'] = 'qrCode'
                props['expression'] = qr_code_el.findtext('c:codeExpression', '', self.ns)
            else:
                return None            
        return props

    def evaluate_expression(self, expression, record, evaluation_time='Now'):
        if not isinstance(expression, str):
            return str(expression or '')

        if evaluation_time == 'Report' and expression.startswith('" " + $V{PAGE_NUMBER}'):
            return '{totalPages}'

        token_regex = re.compile(r'(\"(?:\\\"|.)*?\")|(\(\s*.*?\s*\?\s*.*?\s*:\s*.*?\))|(\$[PFV]\{[\w\.]+\})|(\+)|(\w+\(\s*.*?\s*\))')
        tokens = token_regex.findall(expression)
        result_parts = []

        for token_group in tokens:
            string_literal, ternary_op, var_field_param, operator, function = token_group

            if string_literal:
                result_parts.append(string_literal[1:-1].replace('\\"', '"').replace('\\n', '\n'))
            elif var_field_param:
                var_type = var_field_param[1]
                name = var_field_param[3:-1]
                if var_type == 'P':
                    value = self.parameters.get(name, '')
                elif var_type == 'F':
                    value = record.get(name, '')
                elif var_type == 'V':
                    if name == 'PAGE_NUMBER':
                        value = str(self.pdf.page_no()) if evaluation_time != 'Report' else str(self.pdf.page_no())
                    elif name == 'TOTAL_PAGE_COUNT':
                        value = '{totalPages}'
                    elif name == 'REPORT_COUNT':
                        value = str(self.record_number)
                    else:
                        value = self.variables.get(name, {}).get('value', '')
                result_parts.append(str(value or ''))
            elif ternary_op:
                ternary_match = re.fullmatch(r'\(\s*(?P<condition>.*?)\s*\?\s*(?P<true_val>.*?)\s*:\s*(?P<false_val>.*?)\s*\)', ternary_op, re.DOTALL)
                if ternary_match:
                    d = ternary_match.groupdict()
                    condition, true_val, false_val = d['condition'].strip(), d['true_val'].strip(), d['false_val'].strip()
                    cond_result = False
                    cond_field_match = re.search(r'\$([PFV])\{([\w\.]+)\}\s*([!=]=)\s*(null|\"\")', condition)
                    if cond_field_match:
                        var_type, name, op, _ = cond_field_match.groups()
                        value = (
                            self.parameters.get(name) if var_type == 'P' else
                            record.get(name) if var_type == 'F' else
                            self.variables.get(name, {}).get('value')
                        )
                        is_null = value is None or str(value).strip() in ['', 'None']
                        cond_result = is_null if op == '==' else not is_null
                    elif '.isEmpty()' in condition:
                        field_match = re.search(r'\$([PFV])\{([\w\.]+)\}\.isEmpty\(\)', condition)
                        if field_match:
                            var_type, name = field_match.groups()
                            value = (
                                self.parameters.get(name) if var_type == 'P' else
                                record.get(name) if var_type == 'F' else
                                self.variables.get(name, {}).get('value')
                            )
                            cond_result = value is None or str(value).strip() == ''
                    chosen_part = true_val if cond_result else false_val
                    result_parts.append(str(self.evaluate_expression(chosen_part, record, evaluation_time) or ''))
            elif function:
                func_match = re.match(r'(\w+)\(\s*(.*?)\s*\)', function)
                if func_match:
                    func_name, args = func_match.groups()
                    args = self.evaluate_expression(args, record, evaluation_time)
                    if func_name == 'STR':
                        result_parts.append(str(args))
                    elif func_name == 'UPPER':
                        result_parts.append(str(args).upper())
                    elif func_name == 'LOWER':
                        result_parts.append(str(args).lower())
                    elif func_name == 'new java.util.Date':
                        result_parts.append(now_datetime().strftime('%Y-%m-%d %H:%M:%S'))
            elif operator:
                continue

        return "".join(result_parts)

    def update_variables(self, record):
        for var_name, var_info in self.variables.items():
            if var_info['calculation'] == 'Count':
                var_info['value'] += 1
            elif var_info['calculation'] == 'Sum':
                expr_val = self.evaluate_expression(var_info['expression'], record)
                try:
                    var_info['value'] += Decimal(expr_val or 0)
                except (decimal.InvalidOperation, ValueError):
                    pass
            elif var_info['calculation'] == 'Nothing':
                var_info['value'] = self.evaluate_expression(var_info['expression'], record)

    def calculate_band_height(self, band, record):
        if not band:
            return 0, {}
        
        max_h = band.get('height', 0)
        element_heights = {}

        for element in band['elements']:
            h = element['height']
            if element.get('type') in ['staticText', 'textField'] and element.get('textAdjust') == 'StretchHeight':
                _, stretched_h = self.calculate_element_size(element, record)
                h = max(h, stretched_h)
            element_heights[id(element)] = h

        final_band_height = band.get('height', 0)
        for element in band['elements']:
            element_bottom_pos = element['y'] + element_heights[id(element)]
            final_band_height = max(final_band_height, element_bottom_pos)
            
        group_heights = {}
        for element in band['elements']:
            group_name = element.get('elementGroup')
            if group_name:
                h = element_heights[id(element)]
                group_heights[group_name] = max(group_heights.get(group_name, 0), h)

        return final_band_height, group_heights

    def prepare_text_for_fpdf(self, element, record):
        raw_text = self.evaluate_expression(element.get('expression'), record, element.get('evaluationTime', 'Now')) if element.get('type') == 'textField' else element.get('text', '')
        pattern = element.get('pattern')
        
        if pattern and raw_text:
            date_format_map = [
                ('yyyy', '%Y'), ('MMM', '%b'), ('MM', '%m'), ('dd', '%d'),
                ('HH', '%H'), ('mm', '%M'), ('ss', '%S')
            ]
            
            if any(p[0] in pattern for p in date_format_map):
                try:
                    dt = None
                    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
                        try:
                            dt = datetime.strptime(str(raw_text).split('.')[0], fmt)
                            break
                        except (ValueError, TypeError):
                            continue
                    
                    if dt:
                        py_pattern = pattern
                        for jr_p, py_p in date_format_map:
                            py_pattern = py_pattern.replace(jr_p, py_p)
                        raw_text = dt.strftime(py_pattern)
                except Exception:
                    pass
            elif re.match(r'^[#,\.0]+$', pattern):
                try:
                    val = Decimal(raw_text)
                    num_decimals = pattern.split('.')[1].count('0') if '.' in pattern else 0
                    raw_text = f"{val:,.{num_decimals}f}"
                except (decimal.InvalidOperation, ValueError, TypeError):
                    pass

        style_name = element.get('style')
        style = self.styles.get(style_name, {}).copy()

        for key in ['fontName', 'fontSize', 'isBold', 'isItalic', 'isUnderline', 'hAlign', 'vAlign', 'forecolor', 'backcolor', 'mode', 'box', 'stretchType', 'textAdjust', 'elementGroup']:
            if element.get(key) is not None:
                style_key = key
                if key == 'hAlign': style_key = 'hTextAlign'
                if key == 'vAlign': style_key = 'vTextAlign'
                style[style_key] = element.get(key)

        final_style = {
            'fontName': style.get('fontName', 'DejaVuSans'),
            'fontSize': style.get('fontSize', 10),
            'fontStyle': ''.join([
                'B' if style.get('isBold', False) else '',
                'I' if style.get('isItalic', False) else '',
                'U' if style.get('isUnderline', False) else ''
            ]),
            'hAlign': {'LEFT': 'L', 'CENTER': 'C', 'RIGHT': 'R', 'JUSTIFIED': 'J'}.get(
                str(style.get('hTextAlign', 'LEFT')).upper(), 'L'
            ),
            'vAlign': str(style.get('vTextAlign', 'TOP')).upper(),
            'forecolor': style.get('forecolor'),
            'backcolor': style.get('backcolor'),
            'mode': style.get('mode'),
            'box': style.get('box'),
            'stretchType': style.get('stretchType'),
            'textAdjust': style.get('textAdjust'),
            'elementGroup': style.get('elementGroup')
        }
        final_style['leading'] = final_style['fontSize'] * 1.2
        
        return str(raw_text or ''), final_style
    
    def resolve_image_path(self, img_path):
        if not img_path:
            return None
        if img_path.startswith('/files/') or img_path.startswith('/private/files/'):
            img_path = frappe.get_site_path('public', img_path.lstrip('/'))
        elif img_path.startswith('http'):
            try:
                response = requests.get(img_path)
                if response.status_code == 200:
                    temp_file = os.path.join(tempfile.gettempdir(), f"img_{uuid.uuid4()}.jpg")
                    with open(temp_file, 'wb') as f:
                        f.write(response.content)
                    self.temp_files.append(temp_file)
                    return temp_file
            except Exception:
                return None
        return img_path if os.path.exists(img_path) else None

    def render_band_list(self, band_list, record, is_header_footer=False):
        for band in band_list:
            band_height, group_heights = self.calculate_band_height(band, record)
            
            if not is_header_footer:
                if (self.running_y + band_height) > (self.page_height - self.margin_bottom):
                    self.pdf.add_page()
            
            band_y_start = self.running_y

            mDebug = f"Band Start\nrunning_y: {self.running_y:.2f}\nband_height: {band_height:.2f}"
            # self.printInPdf(mDebug, x=self.page_width - 175, y=band_y_start)
            
            for element in band['elements']:
                self.render_element(element, band_y_start, record, band_height, group_heights)
            
            self.running_y = band_y_start + band_height
            self.pdf.set_y(self.running_y)

    def render_element(self, element, band_y_start, record, band_final_height, group_heights):
        x = self.margin_left + element['x']
        y = band_y_start + element['y']
        w = element['width']
        h = element['height'] 

        text, style = self.prepare_text_for_fpdf(element, record)
        
        stretch_type = style.get('stretchType')
        if stretch_type == 'ElementGroupHeight':
            group_name = style.get('elementGroup')
            if group_name in group_heights:
                h = group_heights[group_name]
        elif stretch_type in ['RelativeToTallestObject', 'RelativeToBandHeight']:
            h = band_final_height - element['y']
        elif style.get('textAdjust') == 'StretchHeight':
            _, stretched_h = self.calculate_element_size(element, record)
            h = max(h, stretched_h)

        if h <= 0: return

        if element['type'] in ['staticText', 'textField']:
            if style.get('mode') == 'Opaque' and style.get('backcolor'):
                r, g, b = self.hex_to_rgb(style.get('backcolor'))
                self.pdf.set_fill_color(r, g, b)
                self.pdf.rect(x, y, w, h, "F")

            if style.get('box'):
                self.render_box(style['box'], x, y, w, h)
            
            if style.get('forecolor'):
                r, g, b = self.hex_to_rgb(style.get('forecolor'))
                self.pdf.set_text_color(r, g, b)
            else:
                self.pdf.set_text_color(0, 0, 0)                
            
            self.pdf.set_font(style['fontName'], style=style['fontStyle'], size=style['fontSize'])
            
            box_props = style.get('box') or {}
            padding_left = box_props.get('leftPadding', 0)
            padding_right = box_props.get('rightPadding', 0)
            padding_top = box_props.get('topPadding', 0)
            padding_bottom = box_props.get('bottomPadding', 0)

            _, text_h = self.calculate_element_size(element, record)
            
            y_offset = padding_top
            if style['vAlign'] == 'MIDDLE':
                y_offset += (h - text_h - padding_top - padding_bottom) / 2
            elif style['vAlign'] == 'BOTTOM':
                y_offset = h - text_h - padding_bottom

            self.pdf.set_xy(x + padding_left, y + y_offset)
            
            self.pdf.multi_cell(
                w - padding_left - padding_right, 
                style['leading'], text, align=style['hAlign'], border=0
            )
        else:
            if element['type'] == 'image':
                img_path = self.evaluate_expression(element.get('expression'), record)
                img_path = self.resolve_image_path(img_path)
                if img_path:
                    try: self.pdf.image(img_path, x, y, w, h)
                    except Exception: pass
            elif element['type'] == 'qrCode':
                qr_content = self.evaluate_expression(element.get('expression'), record)
                if qr_content:
                    try:
                        qr_img = qrcode.make(qr_content)
                        buffer = io.BytesIO()
                        qr_img.save(buffer, format='PNG')
                        buffer.seek(0)
                        self.pdf.image(buffer, x, y, w, h, type='PNG')
                    except Exception as e:
                        frappe.log_error(f"Failed to generate or render QR Code: {e}", "QR Code Generation Error")
                        self.pdf.set_draw_color(255, 0, 0)
                        self.pdf.rect(x, y, w, h, 'D')
                        self.pdf.line(x, y, x + w, y + h)
                        self.pdf.line(x, y + h, x + w, y)
            elif element['type'] == 'rectangle':
                self.pdf.rect(x, y, w, h)
            elif element['type'] == 'line':
                self.pdf.line(x, y, x + w, y + h)
            elif element['type'] == 'subreport':
                subreport_path = self.evaluate_expression(element.get('expression'), record)
                if subreport_path: self.render_subreport(subreport_path, x, y, w, h, record)
    
    def render_box(self, box, x, y, w, h):
        if box and box.get('pen', {}).get('lineWidth', 0) > 0:
            pen = box['pen']
            r, g, b = self.hex_to_rgb(pen.get('lineColor', '#000000'))
            self.pdf.set_draw_color(r, g, b)
            self.pdf.set_line_width(pen['lineWidth'])
            self.pdf.rect(x, y, w, h, 'D')

    def render_subreport(self, subreport_path, x, y, w, h, record):
        try:
            sub_renderer = JasperReportRenderer_v2(subreport_path, f"subreport_{uuid.uuid4()}.pdf", None, self.parameters)
            sub_renderer.data = [record]
            sub_renderer.generate()
            self.pdf.image(sub_renderer.output_file, x, y, w, h)
            self.temp_files.append(sub_renderer.output_file)
        except Exception as e:
            frappe.log_error(f"Subreport rendering failed: {e}")

    def calculate_element_size(self, element, record):
        text, style = self.prepare_text_for_fpdf(element, record)
        self.pdf.set_font(style['fontName'], style=style['fontStyle'], size=style['fontSize'])
        
        box_props = style.get('box') or {}
        w = element['width'] - box_props.get('leftPadding', 0) - box_props.get('rightPadding', 0)
        
        lines = self.pdf.multi_cell(w=w, h=style['leading'], txt=text, split_only=True)
        h = len(lines) * style['leading']
        return element['width'], h

    def hex_to_rgb(self, hex_color):
        if not hex_color or hex_color[0] != '#':
            return (0, 0, 0)
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def generate(self):
        self.parse_jrxml()
        self.fetch_data()
        self.pdf = ReportPDF('P', 'pt', (self.page_width, self.page_height))
        self.pdf.setup(self)
        self.pdf.set_margins(self.margin_left, self.margin_top, self.margin_right)
        self.pdf.set_auto_page_break(True, margin=self.margin_bottom)
            
        try:
            self.pdf.add_font('DejaVuSans', '', os.path.join(self.fonts_path, 'DejaVuSans.ttf'))
            self.pdf.add_font('DejaVuSans', 'B', os.path.join(self.fonts_path, 'DejaVuSans-Bold.ttf'))
            self.pdf.add_font('DejaVuSans', 'I', os.path.join(self.fonts_path, 'DejaVuSerif-Italic.ttf'))
            self.pdf.add_font('DejaVuSans', 'BI', os.path.join(self.fonts_path, 'DejaVuSans-BoldOblique.ttf'))
        except Exception as e:
            frappe.log_error("Font loading failed",f"Font loading failed: {e}. Make sure all DejaVuSans font files are in the fonts folder.")
            

        self.pdf.add_page()
        self.running_y = self.margin_top
        
        first_record = self.data[0] if self.data else {}
        self.render_band_list(self.bands.get('title', []), first_record, is_header_footer=True)
        self.render_band_list(self.bands.get('pageHeader', []), first_record, is_header_footer=True)
        self.render_band_list(self.bands.get('columnHeader', []), first_record, is_header_footer=True)

        last_group_values = {name: None for name in self.groups}
        for i, record in enumerate(self.data):
            self.record_number = i + 1
            for group_name, group_info in self.groups.items():
                current_value = self.evaluate_expression(group_info['expression'], record)
                if current_value != last_group_values[group_name]:
                    if last_group_values[group_name] is not None:
                        previous_record = self.data[i-1]
                        self.render_band_list(self.bands['groupFooter'].get(group_name, []), previous_record)
                    self.render_band_list(self.bands['groupHeader'].get(group_name, []), record)
                    last_group_values[group_name] = current_value
                    for var_name, var in self.variables.items():
                        if var['resetType'] == 'Group' and var.get('resetGroup') == group_name:
                            var['value'] = 0 if var['calculation'] in ["Count", "Sum"] else None
            self.update_variables(record)
            self.render_band_list(self.bands.get('detail', []), record)

        for group_name in reversed(list(self.groups.keys())):
            if last_group_values[group_name] is not None:
                self.render_band_list(self.bands['groupFooter'].get(group_name, []), self.data[-1] if self.data else {})

        last_record = self.data[-1] if self.data else {}
        summary_bands = self.bands.get('summary', [])
        summary_h = sum(self.calculate_band_height(b, last_record)[0] for b in summary_bands)

        final_footer_bands = self.bands.get('lastPageFooter', []) or self.bands.get('pageFooter', [])
        final_footer_h = sum(self.calculate_band_height(b, last_record)[0] for b in final_footer_bands)

        if (self.running_y + summary_h + final_footer_h) > (self.page_height - self.margin_bottom):
            self.pdf.add_page()
        
        self.is_last_page_rendering = True
        
        if summary_bands:
            self.render_band_list(summary_bands, last_record)

        if final_footer_bands:
            self.running_y = self.page_height - self.margin_bottom - final_footer_h
            self.render_band_list(final_footer_bands, last_record, is_header_footer=True)
            
        self.pdf.output(self.output_file)
        self.cleanup_temp_files()
        return self.save_pdf_to_frappe()

    def save_pdf_to_frappe(self):
        try:
            with open(self.output_file, "rb") as fileobj:
                filedata = fileobj.read()
            self.filecontent = filedata
            if self.pdf_file_save:
                file_doc = frappe.new_doc("File")
                file_doc.file_name = os.path.basename(self.output_file)
                file_doc.folder = "Home/Attachments"
                file_doc.is_private = 0
                file_doc.content = filedata
                file_doc.save(ignore_permissions=True)
                self.output_file = file_doc.file_url
        except Exception as e:
            frappe.log_error(f"Error saving PDF to Frappe File: {e}", "JasperReportRenderer")
            frappe.throw(f"Error saving PDF to Frappe: {e}")

    def cleanup_temp_files(self):
        for f in self.temp_files:
            try:
                os.remove(f)
            except OSError:
                pass

@frappe.whitelist()
def generate_jasper_report(**args):
    # def generate_jasper_report(jrxml_filename, sql_query=None, output_filename="report.pdf", parameters=None):            
    parameters = frappe.parse_json(parameters) if isinstance(parameters, str) else (parameters or {})
    
    if not args.get("output_filename"):
        args.set("output_filename","report.pdf")
    # unique_name = f"{os.path.splitext(args.get("output_filename"))[0]}_{frappe.generate_hash(length=8)}.pdf"
    # args.set("output_filename",unique_name)
    
    if 'CurrentUser' not in args.get("parameters"):
        parameters['CurrentUser'] = frappe.session.user
                
    try:
        # renderer = JasperReportRenderer_v2(jrxml_filename, unique_name, sql_query, parameters)
        renderer = JasperReportRenderer_v2(args.get("jrxml_filename"), args.get("output_filename"), args.get("sql_query"))
        file_url = renderer.generate()
        if args.get("ref_doctype") and args.get("ref_docname"):
            make_layout_log(ref_doctype=args.get("ref_doctype"),ref_docname=args.get("ref_docname"),layout_name=args.get("name"),output_name=args.get("output_name"),output_type=args.get("output_type"),file_path=file_url)        
        
        # frappe.msgprint(f"Report generated: <a href='{file_url}' target='_blank'>Download PDF</a>", indicator='green', title='Success')
        return file_url
    except Exception as e:
        frappe.log_error(frappe.get_traceback())
        frappe.throw(f"Failed to generate report: {e}")
        
        
@frappe.whitelist(allow_guest=True)
def download_pdf(
	layout_name: str,
    docname:str
):
    doc = frappe.get_doc("Hns Layout Choice", layout_name)
    renderer = JasperReportRenderer_v2(doc.jrxml_filename, doc.output_filename, doc.sql_query)
    if "%s" in doc.sql_query and docname:
        renderer.docname = set(docname.split(','))
        make_layout_log(ref_doctype=doc.get("reference_doctype"),ref_docname=docname,layout_name=doc.get("name"),output_name=doc.get("output_name"),output_type=doc.get("output_type"),file_path="")
    
    renderer.pdf_file_save = False    
    renderer.generate()
    if renderer.filecontent:
        frappe.local.response.filename = "{name}.pdf".format(name=doc.output_filename.replace(" ", "-").replace("/", "-"))
        frappe.local.response.filecontent = renderer.filecontent
        frappe.local.response.type = "pdf"
        
