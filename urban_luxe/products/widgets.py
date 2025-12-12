from django import forms
from django.utils.safestring import mark_safe


class ColorPickerWidget(forms.TextInput):
    """Custom widget for color picking"""

    class Media:
        css = {
            'all': ('https://cdn.jsdelivr.net/npm/@simonwep/pickr@1.8.2/dist/themes/classic.min.css',)
        }
        js = (
            'https://cdn.jsdelivr.net/npm/@simonwep/pickr@1.8.2/dist/pickr.min.js',
        )

    def render(self, name, value, attrs=None, renderer=None):
        html = super().render(name, value, attrs, renderer)

        color_picker_html = f'''
        <div id="color-picker-{name}" style="margin-top: 5px;"></div>
        <script>
        document.addEventListener('DOMContentLoaded', function() {{
            const pickr = Pickr.create({{
                el: '#color-picker-{name}',
                theme: 'classic',
                default: '{value or "#000000"}',
                swatches: [
                    '#000000', '#ffffff', '#ff0000', '#00ff00', '#0000ff',
                    '#ffff00', '#ff00ff', '#00ffff', '#ffa500', '#800080',
                    '#008000', '#800000', '#008080', '#000080', '#808000'
                ],
                components: {{
                    preview: true,
                    opacity: false,
                    hue: true,
                    interaction: {{
                        hex: true,
                        rgba: true,
                        hsla: false,
                        hsva: false,
                        cmyk: false,
                        input: true,
                        clear: false,
                        save: true
                    }}
                }}
            }});
            
            pickr.on('save', (color, instance) => {{
                const hexColor = color.toHEXA().toString();
                document.getElementById('id_{name}').value = hexColor;
                instance.hide();
            }});
        }});
        </script>
        '''

        return mark_safe(html + color_picker_html)
