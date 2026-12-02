"""Widgets for levain's `gpui-kit` component set (gpui 0.3.9,
gpui-kit 0.7.3). Generated from its manifest by
``briochette.components.generate``: do not edit."""

from briochette.components import Component

SET = ('gpui-kit', 'c76030cc63297c74')
__all__ = ['KitTag', 'KitProgress', 'KitSpinner', 'KitSkeleton', 'KitKbd']


class KitTag(Component):
    """A small status label."""

    TAG = 'kit-tag'
    SET = SET
    CHILDREN = True
    ATTRS = {'variant': ('enum', ('primary', 'secondary', 'danger', 'success', 'warning', 'info')), 'outline': ('boolean', None), 'pill': ('boolean', None), 'small': ('boolean', None)}
    EVENTS = ()

    def setVariant(self, value):
        """Its color. Secondary unless set."""
        self._set('variant', value)

    def variant(self):
        return self._get('variant')

    def setOutline(self, value):
        """A border without a fill."""
        self._set('outline', value)

    def outline(self):
        return self._get('outline')

    def setPill(self, value):
        """Fully rounded ends."""
        self._set('pill', value)

    def pill(self):
        return self._get('pill')

    def setSmall(self, value):
        """The small size."""
        self._set('small', value)

    def small(self):
        return self._get('small')


class KitProgress(Component):
    """A horizontal progress bar, named by its `aria-label`."""

    TAG = 'kit-progress'
    SET = SET
    CHILDREN = False
    ATTRS = {'value': ('number', None), 'loading': ('boolean', None)}
    EVENTS = ()

    def setValue(self, value):
        """How far along, 0 to 100."""
        self._set('value', value)

    def value(self):
        return self._get('value')

    def setLoading(self, value):
        """An indeterminate animation in place of `value`."""
        self._set('loading', value)

    def loading(self):
        return self._get('loading')


class KitSpinner(Component):
    """A spinning loading indicator."""

    TAG = 'kit-spinner'
    SET = SET
    CHILDREN = False
    ATTRS = {'size': ('enum', ('xsmall', 'small', 'medium', 'large'))}
    EVENTS = ()

    def setSize(self, value):
        """Medium unless set."""
        self._set('size', value)

    def sizeAttribute(self):
        return self._get('size')


class KitSkeleton(Component):
    """A pulsing placeholder for content still loading. Size it with `class`."""

    TAG = 'kit-skeleton'
    SET = SET
    CHILDREN = False
    ATTRS = {'secondary': ('boolean', None)}
    EVENTS = ()

    def setSecondary(self, value):
        """The secondary color."""
        self._set('secondary', value)

    def secondary(self):
        return self._get('secondary')


class KitKbd(Component):
    """A keyboard shortcut, drawn as keycaps."""

    TAG = 'kit-kbd'
    SET = SET
    CHILDREN = False
    ATTRS = {'keys': ('string', None), 'outline': ('boolean', None)}
    EVENTS = ()

    def setKeys(self, value):
        """The keystroke, as GPUI writes it (`cmd-k`, `ctrl-shift-p`)."""
        self._set('keys', value)

    def keys(self):
        return self._get('keys')

    def setOutline(self, value):
        """Outlined keycaps."""
        self._set('outline', value)

    def outline(self):
        return self._get('outline')
