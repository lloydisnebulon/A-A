import asyncio
from playwright.async_api import async_playwright, expect
import pathlib

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Get the absolute path to the HTML file
        html_file_path = str(pathlib.Path('./army_builder.html').resolve())

        # 1. Go to the local HTML file
        await page.goto(f"file://{html_file_path}")

        # 2. Upload the units JSON file to load unit data
        units_json_path = str(pathlib.Path('./jules-scratch/verification/units.json').resolve())
        await page.set_input_files('#fileInput', units_json_path)

        # 3. Wait for the "Tiger I" unit to appear in the available list
        await expect(page.locator('.unit-card', has_text='Tiger I')).to_be_visible()

        # 4. Switch to list view for Army A
        await page.locator('#army-A .view-switch .list').click()

        # 5. Add the Tiger I to "Hær A"
        await page.locator('.unit-card', has_text='Tiger I').get_by_role('button', name='Legg til i hær').click()
        await page.locator('.add-menu.open').get_by_role('button', name='Hær A').click()

        # 6. Verify the unit was added to the list view
        await expect(page.locator('#listA .unit-card', has_text='Tiger I')).to_be_visible()

        # 7. Take a screenshot to visually confirm the slimmer list view
        screenshot_path = 'jules-scratch/verification/verification.png'
        await page.screenshot(path=screenshot_path)
        print(f"Screenshot saved to {screenshot_path}")

        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())