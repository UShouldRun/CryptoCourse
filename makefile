P ?=

.phony: zip

zip:
	zip -r group_E_202510347_202206312_202306640_w${P}.zip p${P} -x "*.key" "*.p12"
