// Execute the actual inline dashboard model; no copied simulation implementation.
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '../transitops_m/dashboard.html'), 'utf8');
const source = html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/\ninit\(\);\s*$/, '\n');
const fixtures = JSON.parse(fs.readFileSync(0, 'utf8'));
const results = fixtures.map(fixture => {
  const context = vm.createContext({document: {addEventListener() {} }});
  vm.runInContext(source, context);
  context.fixture = fixture;
  return vm.runInContext(`
    data = initial();
    Object.assign(data.buses['BUS-01'], fixture.bus || {});
    data.interlock_fault = fixture.interlock_fault || false;
    fixture.commands.map(command => {
      let error = null;
      try { simulatedCommand(command.command, command); }
      catch (failure) { error = failure.message; }
      return JSON.parse(JSON.stringify({error, state: {...data, events: data.events.slice(-20)}}));
    });
  `, context);
});
process.stdout.write(JSON.stringify(results));
