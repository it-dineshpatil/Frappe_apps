(()=>{hrms.HierarchyChartMobile=class{constructor(e,t,i){this.page=t.page,this.method=i,this.doctype=e,this.page.main.css({"min-height":"300px","max-height":"600px",overflow:"auto",position:"relative"}),this.page.main.addClass("frappe-card"),this.nodes={},this.setup_node_class()}setup_node_class(){let e=this;this.Node=class{constructor({id:t,parent:i,parent_id:a,image:s,name:n,title:l,expandable:r,connections:d,is_root:o}){$.extend(this,arguments[0]),this.expanded=0,e.nodes[this.id]=this,e.make_node_element(this),e.setup_node_click_action(this),e.setup_edit_node_action(this)}}}make_node_element(e){let t=frappe.render_template("node_card",{id:e.id,name:e.name,title:e.title,doctype:e.doctype,image:e.image,parent:e.parent_id,connections:e.connections,is_mobile:!0});e.parent.append(t),e.$link=$(`[id="${e.id}"]`),e.$link.addClass("mobile-node")}show(){if(this.page.main.find('[data-fieldname="company"]').length)return;let e=this,t=this.page.add_field({fieldtype:"Link",options:"Company",fieldname:"company",placeholder:__("Select Company"),default:frappe.defaults.get_default("company"),only_select:!0,reqd:1,change:()=>{e.company="",t.get_value()&&e.company!=t.get_value()&&(e.company=t.get_value(),e.make_svg_markers(),e.$sibling_group&&e.$sibling_group.remove(),e.$sibling_group=$('<div class="sibling-group mt-4 mb-4"></div>'),e.page.main.append(e.$sibling_group),e.setup_hierarchy(),e.render_root_nodes())}});t.refresh(),$('[data-fieldname="company"]').trigger("change")}make_svg_markers(){$("#arrows").remove(),this.page.main.prepend(`
			<svg id="arrows" width="100%" height="100%">
				<defs>
					<marker id="arrowhead-active" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="6" markerHeight="6" orient="auto" fill="var(--gray-500)">
						<path d="M 0 0 L 10 5 L 0 10 z"></path>
					</marker>
					<marker id="arrowhead-collapsed" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="6" markerHeight="6" orient="auto" fill="var(--gray-300)">
						<path d="M 0 0 L 10 5 L 0 10 z"></path>
					</marker>

					<marker id="arrowstart-active" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="8" markerHeight="8" orient="auto" fill="var(--gray-500)">
						<circle cx="4" cy="4" r="3.5" fill="white" stroke="var(--gray-500)"/>
					</marker>
					<marker id="arrowstart-collapsed" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="8" markerHeight="8" orient="auto" fill="var(--gray-300)">
						<circle cx="4" cy="4" r="3.5" fill="white" stroke="var(--gray-300)"/>
					</marker>
				</defs>
				<g id="connectors" fill="none">
				</g>
			</svg>`)}setup_hierarchy(){$("#connectors").empty(),this.$hierarchy&&this.$hierarchy.remove(),this.$sibling_group&&this.$sibling_group.empty(),this.$hierarchy=$(`<ul class="hierarchy-mobile">
				<li class="root-level level"></li>
			</ul>`),this.page.main.append(this.$hierarchy)}render_root_nodes(){let e=this;frappe.call({method:e.method,args:{company:e.company}}).then(t=>{if(t.message.length){let i=e.$hierarchy.find(".root-level");i.empty(),$.each(t.message,(a,s)=>new e.Node({id:s.id,parent:i,parent_id:"",image:s.image,name:s.name,title:s.title,expandable:!0,connections:s.connections,is_root:!0}))}})}expand_node(e){let t=this.selected_node&&this.selected_node.id===e.id;if(this.set_selected_node(e),this.show_active_path(e),this.$sibling_group){let i=this.$sibling_group.find(".node-group").attr("data-parent");e.parent_id!=""&&e.parent_id!=i&&this.$sibling_group.empty()}if(!t){this.refresh_connectors(e.parent_id,e.id);let i=$(`[id="${e.parent_id}"]`).attr("data-parent");this.refresh_connectors(i,e.parent_id)}if(e.expandable&&!e.expanded)return this.load_children(e)}collapse_node(){let e=this.selected_node;if(e.expandable&&e.$children){e.$children.hide(),e.expanded=0;let t=e.$link.parent();t.prepend('<div class="collapsed-level d-flex flex-row"></div>'),t.find(".collapsed-level").append(e.$link),frappe.run_serially([()=>this.get_child_nodes(e.parent_id,e.id),i=>this.get_node_group(i,e.parent_id),i=>t.find(".collapsed-level").append(i),()=>this.setup_node_group_action()])}}show_active_path(e){$(`[id="${e.parent_id}"]`).addClass("active-path")}load_children(e){this.company||frappe.throw(__("Please select a company first")),frappe.run_serially([()=>this.get_child_nodes(e.id),t=>this.render_child_nodes(e,t)])}get_child_nodes(e,t=null){let i=this;return new Promise(a=>{frappe.call({method:i.method,args:{parent:e,company:i.company,exclude_node:t}}).then(s=>a(s.message))})}render_child_nodes(e,t){e.$children||(e.$children=$('<ul class="node-children"></ul>').hide().appendTo(e.$link.parent()),e.$children.empty(),t&&$.each(t,(i,a)=>{this.add_node(e,a),$(`[id="${a.id}"]`).addClass("active-child"),setTimeout(()=>{this.add_connector(e.id,a.id)},250)})),e.$children.show(),e.expanded=1}add_node(e,t){var i=$('<li class="child-node"></li>');return new this.Node({id:t.id,parent:i.appendTo(e.$children),parent_id:e.id,image:t.image,name:t.name,title:t.title,expandable:t.expandable,connections:t.connections,children:null})}add_connector(e,t){let i=document.getElementById(`${e}`),a=document.getElementById(`${t}`),s=document.createElementNS("http://www.w3.org/2000/svg","path"),n=null;$(`[id="${e}"]`).hasClass("active")?n=this.get_connector_for_active_node(i,a):$(`[id="${e}"]`).hasClass("active-path")&&(n=this.get_connector_for_collapsed_node(i,a)),s.setAttribute("d",n),this.set_path_attributes(s,e,t),document.getElementById("connectors").appendChild(s)}get_connector_for_active_node(e,t){let i={x:e.offsetLeft+20,y:e.offsetTop+e.offsetHeight},a={x:t.offsetLeft-5,y:t.offsetTop+t.offsetHeight/2};return"M"+i.x+","+i.y+" L"+i.x+","+(a.y-10)+" a10,10 1 0 0 10,10 L"+a.x+","+a.y}get_connector_for_collapsed_node(e,t){let i={x:e.offsetLeft+20,y:e.offsetTop+e.offsetHeight},a={x:t.offsetLeft+20,y:t.offsetTop};return"M"+i.x+","+i.y+" L"+a.x+","+a.y}set_path_attributes(e,t,i){e.setAttribute("data-parent",t),e.setAttribute("data-child",i);let a=$(`[id="${t}"]`);a.hasClass("active")?(e.setAttribute("class","active-connector"),e.setAttribute("marker-start","url(#arrowstart-active)"),e.setAttribute("marker-end","url(#arrowhead-active)")):a.hasClass("active-path")&&e.setAttribute("class","collapsed-connector")}set_selected_node(e){this.selected_node&&this.selected_node.$link.removeClass("active"),this.selected_node=e,e.$link.addClass("active")}setup_node_click_action(e){let t=this,i=$(`[id="${e.id}"]`);i.click(function(){let a=null;e.is_root?(a=$(this).detach(),t.$hierarchy.empty(),$("#connectors").empty(),t.add_node_to_hierarchy(a,e)):i.is(":visible")&&i.hasClass("active-path")?(t.remove_levels_after_node(e),t.remove_orphaned_connectors()):(a=$(this).detach(),t.add_node_to_hierarchy(a,e),t.collapse_node()),t.expand_node(e)})}setup_edit_node_action(e){let t=$(`[id="${e.id}"]`),i=this;t.find(".btn-edit-node").click(function(){frappe.set_route("Form",e.doctype,e.id)})}setup_node_group_action(){let e=this;$(".node-group").on("click",function(){let t=$(this).attr("data-parent");t==""?(e.setup_hierarchy(),e.render_root_nodes()):e.expand_sibling_group_node(t)})}add_node_to_hierarchy(e,t){this.$hierarchy.append('<li class="level"></li>'),e.removeClass("active-child active-path"),this.$hierarchy.find(".level:last").append(e);let i=this.nodes[t.id];i.expanded=0,i.$children=null,this.nodes[t.id]=i}get_node_group(e,t,i=!0){let a=2,s=e.slice(0,a),n=e.slice(a),l=s.map(r=>this.get_avatar(r)).join("");if(n.length===1){let r=n[0];l+=this.get_avatar(r)}else n.length>1&&(l=`
				${l}
				<span class="avatar avatar-small">
					<div class="avatar-frame standard-image avatar-extra-count"
						title="${n.map(r=>r.name).join(", ")}">
						+${n.length}
					</div>
				</span>
			`);if(l){let r=$(`<div class="node-group card cursor-pointer" data-parent=${t}>
					<div class="avatar-group right overlap">
						${l}
					</div>
				</div>`);return i&&r.addClass("collapsed"),r}return null}get_avatar(e){return`<span class="avatar avatar-small" title="${e.name}">
			<span class="avatar-frame" src=${e.image} style="background-image: url(${e.image})"></span>
		</span>`}expand_sibling_group_node(e){let t=this.nodes[e],i=t.$link;i.removeClass("active-child active-path"),t.expanded=0,t.$children=null,this.nodes[i.id]=t,frappe.run_serially([()=>this.get_child_nodes(t.parent_id,t.id),a=>this.get_node_group(a,t.parent_id,!1),a=>{a&&this.$sibling_group.empty().append(a)},()=>this.setup_node_group_action(),()=>this.reattach_and_expand_node(i,t)])}reattach_and_expand_node(e,t){var i=e.detach();this.$hierarchy.empty().append(`
			<li class="level"></li>
		`),this.$hierarchy.find(".level").append(i),$("#connectors").empty(),this.expand_node(t)}remove_levels_after_node(e){let t=$(`[id="${e.id}"]`).parent().parent().index();t=$(".hierarchy-mobile > li:eq("+t+")"),t.nextAll("li").remove();let i=this.nodes[e.id],a=t.find(`[id="${e.id}"]`).detach();a.removeClass("active-child active-path"),i.expanded=0,i.$children=null,t.empty().append(a)}remove_orphaned_connectors(){let e=$("#connectors > path");$.each(e,(t,i)=>{let a=$(i).data("parent"),s=$(i).data("child");$(`[id="${a}"]`).length&&$(`[id="${s}"]`).length||$(i).remove()})}refresh_connectors(e,t){!e||($(`path[data-parent="${e}"]`).remove(),this.add_connector(e,t))}};frappe.templates.so_node_card=`<div class="node-card card cursor-pointer node-type-{%= frappe.scrub(doctype) %}" id="{%= id %}" data-parent="{%= parent %}" data-doctype="{%= doctype %}" >
	<div class="node-meta d-flex flex-row">
		{% if image %}
			<div class="mr-3">
				<span class="avatar node-image" title="{{ name }}">
					<span class="avatar-frame" src={{image}} style="background-image: url('{{ image }}')"></span>
				</span>
			</div>
		{% endif %}
		<div>
			<div class="node-name d-flex flex-row justify-content-between align-items-center mb-1">
				<div><span class="text-muted ellipsis">{{ name }}</span></div>
				<div class="align-items-right status-node">
					{% if status == 1 %}
						<span class ="status-node submitted">
							Submitted
						</span>
					{% else %}
						{% if status == 0 %}
							<span class ="status-node draft">
								Draft
							</span>
						{% else %}
							<span class ="status-node cancelled">
								Cancelled
							</span>
						{% endif %}
					{% endif %}
				</div>
			</div>
			<div class="node-info d-flex flex-row justify-content-between align-items-center mb-1">
				<div class="node-title text-muted ellipsis">
					{% if title %}
						Customer :{{ title }}<br>
					{% endif %}
					{% if total_qty %}
						Qty :{{ total_qty }}<br>
					{% endif %}
					{% if total %}
						Amount :{{ total }}<br>
					{% endif %}
					{% if date %}
						Date :{{ date }}<br>
					{% endif %}
					{% if doctype == "Payment Entry" %}
						{% if mode_of_payment %}
							Payment Mode: {{ mode_of_payment }}
						{% endif %}
					{% endif %}

					{% if is_mobile %}
						&nbsp;{{ connections }} <span class="fa fa-level-down"></span>
					{% else %}
						{% if connections > 0 %}
							{% if connections == 1 %}
								<span class="node-connections" >Record :{{ connections }}<br></span>
							{% else %}
								<span class="node-connections">Records :{{ connections }}<br></span>
							{% endif %}
						{% endif %}
					{% endif %}
					
				</div>
			</div>
			<div>
				<div class="btn-sm btn-edit-node d-flex align-items-center">
					<a class="node-edit-icon">
						<svg class="es-icon es-line icon-xs icon">
							<use href="#es-line-edit"></use>
						</svg>
					</a>
					<span class="edit-chart-node text-lg ms-1">{{ __("Edit") }}</span>
				</div>
			</div>
			
		</div>
	</div>
</div>
`;})();
//# sourceMappingURL=hierarchy-chart.bundle.6HCXQX3J.js.map
