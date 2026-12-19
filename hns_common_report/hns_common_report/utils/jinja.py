

def default_formatter(value, row, column, data):
    # green~merge_print_col-formatter_col:8-formatter_fld:challan
    # print("Line 265",value)
    # print("Line 266",data)
    # print("Line 267",column)
    style_css = "display:block;"
    if data and data.get("formatter"):
        madd_class = "hns"
        grp_for = data.get("formatter").split('~')
        if data.get("rep_group_field"):
            madd_class = "hns_grp_hdr"
            if column.get("fieldname") != data.get("rep_group_field"):
                style_css += "content-visibility:hidden;"
                value = ""

        
        # print("Line 272",grp_for)
        if grp_for:
            grp_colour = grp_for[0]
            # print("Line 275",grp_colour)
            if len(grp_for)>1:
                grp_merge = grp_for[1].split("-")

                if "merge_print_col" in grp_merge:
                    madd_class = "hns_grp_hdr"
                else:
                    madd_class = "hns_grp_tot"

        
        group_colour = "red green blue maroon purple cyan magenta bold"            
        if grp_for and len(grp_for)>0:
            # print("Line 382",grp_for[0])
            if grp_colour in group_colour.split() or grp_for[0][0] == "#":
                # if column and column.fieldtype == "Link":
                #     va = (value).attr("data-value")
                #     if (va):
                #         value = va
                
                if (grp_for[0]):
                    value = f'<span class={madd_class} style="color:{grp_for[0]};{style_css} ">{value}</span>'                
                    # print("Line 295",value)
            else:
                value = f'<span class={madd_class} style={style_css} ">{value}</span>'    


        if "page_eject" in data.get("formatter").split("~"):
            value = '<div class="page-break">' + value + '</div>'

        
        if "tiny" in data.get("formatter").split("~"):
            value = '<span style="font-size:8px;">' + value + '</span>'
        
        
        if "small" in data.get("formatter").split("~"):
            value = '<span style="font-size:10px;">' + value + '</span>'
        

        if "medium" in data.get("formatter").split("~"):
            value = '<span style="font-size:12px;">' + value + '</span>'
        

        # if "normal" in data.get("formatter").split("~"):
        #     value = '<span style="font-size:12px;">' + value + '</span>'    

        if "large" in data.get("formatter").split("~"):
            value = '<span style="font-size:16px;">' + value + '</span>'

    return value
