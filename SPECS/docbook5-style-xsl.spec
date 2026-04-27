%bcond extensions 0

Name:               docbook5-style-xsl
Version:            1.79.2
Release:            1%{?dist}
Summary:            XSL stylesheets for transforming DocBook 5 documents into various formats
Summary(ru):        Набор XSL стилей для преобразования документов DocBook 5 в различные форматы

License:            LicenseRef-Callaway-MIT AND LicenseRef-Callaway-MPLv1.1
URL:                https://github.com/docbook/xslt10-stylesheets
Source0:            https://github.com/docbook/xslt10-stylesheets/releases/download/release%2F%{version}/docbook-xsl-%{version}.tar.bz2
Patch001:           https://www.linuxfromscratch.org/patches/blfs/12.4/docbook-xsl-1.79.2-stack_fix-1.patch

Packager:           NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:             NiceSOFT
Distribution:       NiceOS.Core
BugURL:             https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:          noarch

BuildRequires:      libxml2 >= 2.4.8

Provides:           docbook-xsl-ns = %{version}
Conflicts:          passivetex < 1.21
Requires(post):     libxml2 >= 2.4.8
Requires(postun):   libxml2 >= 2.4.8

%description
This package provides Norman Walsh's XSL stylesheet distribution for DocBook 5,
supporting namespace-aware DocBook documents and transformations into formats
such as HTML, XHTML, XSL-FO, man pages and others. The stylesheets provide
extensive customization capabilities for documentation toolchains.

%description -l ru
Пакет содержит набор XSL-стилей Norman Walsh для DocBook 5 с поддержкой
namespace-aware структуры и преобразования в различные форматы, включая HTML,
XHTML, XSL-FO, man-страницы и другие. Таблицы стилей предоставляют широкие
возможности настройки для цепочек сборки документации.

%if %{with extensions}
%package extensions
Summary:            Extensions for DocBook XSL stylesheets
Summary(ru):        Расширения для XSL стилей DocBook
BuildArch:          noarch
Requires:           %{name} = %{version}-%{release}
Provides:           %{name}-extensions = %{version}-%{release}

%description extensions
Optional extension stylesheets shipped with the DocBook XSL distribution.

%description extensions -l ru
Опциональные расширения (extensions) из набора DocBook XSL.
%endif

%prep
%setup -q -n docbook-xsl-%{version}
%patch001 -p1

%build
# RU: Сборка не требуется.
# EN: No build needed.

%install
DEST=%{buildroot}%{_datadir}/xml/docbook/xsl-stylesheets-%{version}
DOCD=%{buildroot}%{_docdir}/%{name}-%{version}

install -vdm755 "$DEST"
cp -a . "$DEST"

# Если extensions выключены — физически убираем каталог, чтобы не было "unpackaged files".
%if !%{with extensions}
rm -rf "$DEST/extensions"
%endif

# Совместимость: некоторые тулчейны ожидают VERSION.xsl
ln -svf VERSION "$DEST/VERSION.xsl"

# Собственный OASIS XML Catalog для стилей (аккуратнее, чем писать десятки rewrite-* в /etc/xml/catalog)
# В /etc/xml/catalog добавляется только nextCatalog на этот файл.
cat > "$DEST/catalog.xml" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
  <!-- CDN (versioned) -->
  <rewriteSystem systemIdStartString="http://cdn.docbook.org/release/xsl/%{version}"  rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteSystem systemIdStartString="https://cdn.docbook.org/release/xsl/%{version}" rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="http://cdn.docbook.org/release/xsl/%{version}"     rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="https://cdn.docbook.org/release/xsl/%{version}"    rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>

  <!-- CDN (current) -->
  <rewriteSystem systemIdStartString="http://cdn.docbook.org/release/xsl/current"   rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteSystem systemIdStartString="https://cdn.docbook.org/release/xsl/current"  rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="http://cdn.docbook.org/release/xsl/current"        rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="https://cdn.docbook.org/release/xsl/current"       rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>

  <!-- SourceForge legacy xsl-ns -->
  <rewriteSystem systemIdStartString="http://docbook.sourceforge.net/release/xsl-ns/%{version}" rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="http://docbook.sourceforge.net/release/xsl-ns/%{version}"     rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteSystem systemIdStartString="http://docbook.sourceforge.net/release/xsl-ns/current"   rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
  <rewriteURI    uriStartString="http://docbook.sourceforge.net/release/xsl-ns/current"        rewritePrefix="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}"/>
</catalog>
EOF

# Документация/лицензии (без падений, если каких-то файлов нет)
install -vdm755 "$DOCD"
for f in README README.* NEWS NEWS.* RELEASE-NOTES RELEASE-NOTES.* COPYING COPYING.* LICENSE LICENSE.*; do
    [ -f "$f" ] && install -vm644 "$f" "$DOCD/" || :
done

%post
CAT=%{_sysconfdir}/xml/catalog
OURCAT="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}/catalog.xml"

if [ ! -d %{_sysconfdir}/xml ]; then
    install -v -m755 -d %{_sysconfdir}/xml
fi
if [ ! -f "$CAT" ]; then
    %{_bindir}/xmlcatalog --noout --create "$CAT" || :
fi

# убрать хвосты старых версий ЭТОГО ЖЕ пакета (только xsl-stylesheets-*/catalog.xml)
if [ -f "$CAT" ]; then
    for old in $(grep -oE 'file://[^"]*/xml/docbook/xsl-stylesheets-[^"]*/catalog\.xml' "$CAT" 2>/dev/null | sort -u); do
        [ "$old" = "$OURCAT" ] && continue
        %{_bindir}/xmlcatalog --noout --del "$old" "$CAT" 2>/dev/null || :
    done
fi

# обновить ссылку на наш каталог (idempotent)
%{_bindir}/xmlcatalog --noout --del "$OURCAT" "$CAT" 2>/dev/null || :
%{_bindir}/xmlcatalog --noout --add nextCatalog unused "$OURCAT" "$CAT" 2>/dev/null || :


%postun
CAT=%{_sysconfdir}/xml/catalog
OURCAT="file://%{_datadir}/xml/docbook/xsl-stylesheets-%{version}/catalog.xml"

# только при erase, не при upgrade
if [ "$1" -eq 0 ]; then
    [ -f "$CAT" ] && %{_bindir}/xmlcatalog --noout --del "$OURCAT" "$CAT" 2>/dev/null || :
fi


%files
%doc %{_docdir}/%{name}-%{version}
%{_datadir}/xml/docbook/xsl-stylesheets-%{version}/

%if %{with extensions}
%files extensions
%{_datadir}/xml/docbook/xsl-stylesheets-%{version}/extensions/
%endif

%changelog
* Wed Jan 21 2026 NiceOS Team <niceos@ncsgp.ru> - 1.79.2-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС): DocBook XSL stylesheets (ns) with system XML catalog integration
