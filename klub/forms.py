from django import forms

from .models import Rezervacija


class RezervacijaForm(forms.ModelForm):
    """Z3 (#5): obrazec za rezervacijo mize na izbranem dogodku."""

    class Meta:
        model = Rezervacija
        fields = ['miza', 'stevilo_gostov', 'opomba']
        widgets = {
            'opomba': forms.TextInput(attrs={'placeholder': 'npr. rojstni dan, pridemo ob polnoči'}),
        }

    def __init__(self, *args, dogodek, **kwargs):
        super().__init__(*args, **kwargs)
        self.dogodek = dogodek
        # V izbiri so samo mize, ki za ta dogodek še nimajo aktivne rezervacije.
        # Zato obrazec zasedene mize ne sprejme niti, če jo kdo pošlje mimo seznama.
        self.fields['miza'].queryset = dogodek.proste_mize()
        self.fields['miza'].empty_label = 'Izberi mizo'
        self.fields['miza'].error_messages['invalid_choice'] = (
            'Ta miza za ta večer ni več prosta. Izberi drugo.'
        )

    def clean(self):
        podatki = super().clean()
        miza = podatki.get('miza')
        stevilo_gostov = podatki.get('stevilo_gostov')

        if self.dogodek.je_mimo:
            raise forms.ValidationError('Ta dogodek se je že začel, zato rezervacija ni več mogoča.')

        if miza and stevilo_gostov and stevilo_gostov > miza.stevilo_sedezev:
            self.add_error(
                'stevilo_gostov',
                f'Za mizo {miza.oznaka} je največ {miza.stevilo_sedezev} gostov.',
            )

        return podatki
